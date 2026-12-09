from CTFd.models import Users
from CTFd.utils.achievements import get_achievement_progress
from tests.helpers import (
    create_ctfd,
    destroy_ctfd,
    gen_challenge,
    gen_solve,
    login_as_user,
    register_user,
)


def test_achievement_progress_and_player_pages():
    app = create_ctfd()
    with app.app_context():
        register_user(app)
        user = Users.query.filter_by(name="user").first()
        challenges = [
            gen_challenge(
                app.db,
                name="challenge-{}".format(index),
                difficulty="easy",
                value=100,
            )
            for index in range(5)
        ]
        for challenge in challenges:
            gen_solve(
                app.db,
                user_id=user.id,
                challenge_id=challenge.id,
            )

        progress = {
            achievement["id"]: achievement
            for achievement in get_achievement_progress(user)
        }
        assert progress["first-blood"]["earned"] is True
        assert progress["beginner-hacker"]["earned"] is True
        assert progress["skilled-hacker"]["earned"] is False
        assert progress["perfect-score"]["earned"] is True

        client = login_as_user(app, name="user")
        achievements_page = client.get("/achievements")
        profile_page = client.get("/profile")
        leaderboard = client.get("/api/v1/scoreboard").get_json()["data"]

        assert achievements_page.status_code == 200
        assert b"Perfect Score" in achievements_page.data
        assert profile_page.status_code == 200
        assert b"Challenges solved" in profile_page.data
        assert next(item for item in leaderboard if item["account_id"] == user.id)[
            "solves"
        ] == 5
    destroy_ctfd(app)
