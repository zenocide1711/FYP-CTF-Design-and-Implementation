from sqlalchemy import inspect, text


def backfill_challenge_difficulty(connection):
    connection.execute(
        text(
            """
            UPDATE challenges
            SET difficulty = CASE
                WHEN COALESCE(initial, value, 0) <= 150 THEN 'easy'
                WHEN COALESCE(initial, value, 0) <= 250 THEN 'medium'
                ELSE 'hard'
            END
            """
        )
    )
    connection.execute(
        text(
            """
            UPDATE challenges
            SET value = CASE difficulty
                WHEN 'easy' THEN 100
                WHEN 'medium' THEN 200
                ELSE 300
            END
            WHERE function = 'static'
            """
        )
    )


def ensure_sqlite_challenge_difficulty(connection):
    columns = {column["name"] for column in inspect(connection).get_columns("challenges")}
    if "difficulty" not in columns:
        connection.execute(
            text(
                "ALTER TABLE challenges "
                "ADD COLUMN difficulty VARCHAR(16) NOT NULL DEFAULT 'medium'"
            )
        )
        backfill_challenge_difficulty(connection)
