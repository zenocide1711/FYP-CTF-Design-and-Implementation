from flask import Blueprint, render_template

from CTFd.utils import config
from CTFd.utils.achievements import get_profile_stats
from CTFd.utils.config.visibility import scores_visible
from CTFd.utils.decorators import authed_only
from CTFd.utils.decorators.visibility import (
    check_account_visibility,
    check_score_visibility,
)
from CTFd.utils.helpers import get_infos
from CTFd.utils.scores import get_standings
from CTFd.utils.user import get_current_user, is_admin

scoreboard = Blueprint("scoreboard", __name__)


@scoreboard.route("/scoreboard")
@authed_only
@check_score_visibility
def listing():
    infos = get_infos()
    if config.is_scoreboard_frozen():
        infos.append("Scoreboard has been frozen")

    user = get_current_user()
    if is_admin() is True and scores_visible() is False:
        infos.append("Scores are not currently visible to users")
    return render_template(
        "scoreboard.html",
        user=user,
        profile_stats=get_profile_stats(user, admin=True),
        infos=infos,
    )


@scoreboard.route("/leaderboard")
@check_account_visibility
@check_score_visibility
def leaderboard():
    infos = get_infos()

    if config.is_scoreboard_frozen():
        infos.append("Scoreboard has been frozen")

    if is_admin() is True and scores_visible() is False:
        infos.append("Scores are not currently visible to users")

    standings = get_standings()
    return render_template("leaderboard.html", standings=standings, infos=infos)
