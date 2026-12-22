from sqlalchemy import create_engine, text

from CTFd.models import Challenges
from CTFd.plugins.challenges import CTFdStandardChallenge
from CTFd.utils.difficulty import difficulty_for_points, points_for_difficulty
from CTFd.utils.migrations.challenge_difficulty import (
    ensure_sqlite_challenge_difficulty,
)
from tests.helpers import (
    FakeRequest,
    create_ctfd,
    destroy_ctfd,
    gen_flag,
    login_as_user,
    register_user,
)


def test_difficulty_points_are_fixed_and_existing_values_are_inferred():
    app = create_ctfd()
    with app.app_context():
        expected = {"easy": 100, "medium": 200, "hard": 300}
        for difficulty, points in expected.items():
            challenge = CTFdStandardChallenge.create(
                FakeRequest(
                    form={
                        "name": difficulty,
                        "category": "Test",
                        "value": 999,
                        "difficulty": difficulty,
                        "state": "hidden",
                    }
                )
            )
            assert challenge.value == points
            assert challenge.difficulty == difficulty

        assert difficulty_for_points(100) == "easy"
        assert difficulty_for_points(200) == "medium"
        assert difficulty_for_points(300) == "hard"
        assert points_for_difficulty("hard") == 300

        challenge = Challenges.query.filter_by(name="easy").first()
        updated = CTFdStandardChallenge.update(
            challenge, FakeRequest(form={"difficulty": "hard"})
        )
        assert updated.value == 300
        assert updated.difficulty == "hard"
    destroy_ctfd(app)


def test_difficulty_points_are_awarded_once_on_solve():
    app = create_ctfd()
    with app.app_context():
        register_user(app)
        admin = login_as_user(app, name="admin")
        response = admin.post(
            "/api/v1/challenges",
            json={
                "name": "Hard challenge",
                "category": "Web",
                "description": "Test challenge",
                "value": 10,
                "difficulty": "hard",
                "state": "visible",
                "type": "standard",
            },
        )
        challenge_id = response.get_json()["data"]["id"]
        gen_flag(app.db, challenge_id=challenge_id, content="flag")

        user_client = login_as_user(app, name="user")
        challenge_list = user_client.get("/api/v1/challenges")
        assert challenge_list.status_code == 200
        listed_challenge = next(
            item
            for item in challenge_list.get_json()["data"]
            if item["id"] == challenge_id
        )
        assert listed_challenge["difficulty"] == "hard"

        attempt = {"challenge_id": challenge_id, "submission": "flag"}
        first_solve = user_client.post("/api/v1/challenges/attempt", json=attempt)
        duplicate_solve = user_client.post("/api/v1/challenges/attempt", json=attempt)
        score = user_client.get("/api/v1/scoreboard").get_json()["data"]
        personal_score = user_client.get("/scoreboard")
        leaderboard = user_client.get("/leaderboard")
        admin_scoreboard = admin.get("/admin/scoreboard")

        assert first_solve.get_json()["data"]["status"] == "correct"
        assert duplicate_solve.get_json()["data"]["status"] == "already_solved"
        user_score = next(item for item in score if item["name"] == "user")
        assert user_score["score"] == 300
        assert user_score["solves"] == 1
        assert personal_score.status_code == 200
        assert b"My Score" in personal_score.data
        assert leaderboard.status_code == 200
        assert b"Leaderboard" in leaderboard.data
        assert admin_scoreboard.status_code == 200
        assert b"Challenges Solved" in admin_scoreboard.data
    destroy_ctfd(app)


def test_sqlite_upgrade_adds_and_backfills_difficulty():
    engine = create_engine("sqlite://")
    with engine.begin() as connection:
        connection.execute(
            text(
                "CREATE TABLE challenges ("
                "id INTEGER PRIMARY KEY, initial INTEGER, value INTEGER, "
                "function VARCHAR(32))"
            )
        )
        connection.execute(
            text(
                "INSERT INTO challenges (id, initial, value, function) VALUES "
                "(1, NULL, 160, 'static'), "
                "(2, NULL, 500, 'static'), "
                "(3, 300, 240, 'linear')"
            )
        )

        ensure_sqlite_challenge_difficulty(connection)
        rows = connection.execute(
            text("SELECT id, difficulty, value FROM challenges ORDER BY id")
        ).fetchall()
        assert rows == [(1, "medium", 200), (2, "hard", 300), (3, "hard", 240)]

        ensure_sqlite_challenge_difficulty(connection)

    engine.dispose()
