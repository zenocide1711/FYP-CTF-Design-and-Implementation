from CTFd.models import Challenges

ACHIEVEMENTS = (
    {
        "id": "first-blood",
        "name": "First Blood",
        "description": "Solve your first challenge.",
        "icon": "fa-flag",
        "milestone": 1,
    },
    {
        "id": "beginner-hacker",
        "name": "Beginner Hacker",
        "description": "Complete 5 challenges.",
        "icon": "fa-user-ninja",
        "milestone": 5,
    },
    {
        "id": "skilled-hacker",
        "name": "Skilled Hacker",
        "description": "Complete 15 challenges.",
        "icon": "fa-terminal",
        "milestone": 15,
    },
    {
        "id": "expert-hacker",
        "name": "Expert Hacker",
        "description": "Complete 30 challenges.",
        "icon": "fa-user-secret",
        "milestone": 30,
    },
    {
        "id": "perfect-score",
        "name": "Perfect Score",
        "description": "Complete every available challenge.",
        "icon": "fa-trophy",
        "milestone": None,
    },
)


def get_achievement_progress(user):
    solves = user.solves
    solved_ids = {solve.challenge_id for solve in solves}
    available_ids = {
        challenge_id
        for (challenge_id,) in Challenges.query.with_entities(Challenges.id)
        .filter_by(state="visible")
        .all()
    }

    progress = []
    for achievement in ACHIEVEMENTS:
        if achievement["milestone"] is None:
            target = len(available_ids)
            current = len(solved_ids.intersection(available_ids))
            earned = target > 0 and current >= target
        else:
            target = achievement["milestone"]
            current = len(solves)
            earned = current >= target

        progress.append(
            {
                **achievement,
                "current": min(current, target),
                "target": target,
                "earned": earned,
                "percent": min(int(current * 100 / target), 100) if target else 0,
            }
        )

    return progress


def get_profile_stats(user, admin=False):
    solves = user.solves
    difficulty_counts = {"easy": 0, "medium": 0, "hard": 0}
    for solve in solves:
        difficulty = solve.challenge.difficulty
        if difficulty in difficulty_counts:
            difficulty_counts[difficulty] += 1

    account = user.account or user
    achievements = get_achievement_progress(user)
    return {
        "points": account.get_score(admin=admin),
        "solves": len({solve.challenge_id for solve in solves}),
        "rank": account.get_place(admin=admin, numeric=True),
        "difficulty_counts": difficulty_counts,
        "achievements": achievements,
        "earned_achievements": sum(item["earned"] for item in achievements),
    }
