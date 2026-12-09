DIFFICULTY_POINTS = {
    "easy": 100,
    "medium": 200,
    "hard": 300,
}


def normalize_difficulty(value):
    difficulty = str(value).lower()
    if difficulty not in DIFFICULTY_POINTS:
        raise ValueError("Difficulty must be easy, medium, or hard")
    return difficulty


def points_for_difficulty(value):
    return DIFFICULTY_POINTS[normalize_difficulty(value)]


def difficulty_for_points(value):
    try:
        points = int(value)
    except (TypeError, ValueError):
        return "medium"

    if points <= 150:
        return "easy"
    if points <= 250:
        return "medium"
    return "hard"
