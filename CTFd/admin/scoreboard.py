from types import SimpleNamespace

from flask import render_template

from CTFd.admin import admin
from CTFd.models import Solves, Users, db
from CTFd.utils.config import is_teams_mode
from CTFd.utils.decorators import admins_only
from CTFd.utils.modes import get_model
from CTFd.utils.scores import get_standings, get_user_standings


@admin.route("/admin/scoreboard")
@admins_only
def scoreboard_listing():
    standings = list(get_standings(admin=True))
    teams_mode = is_teams_mode()
    user_standings = list(get_user_standings(admin=True)) if teams_mode else None
    model = get_model()
    scored_accounts = {standing.account_id for standing in standings}
    for account in model.query.order_by(model.name.asc()).all():
        if account.id not in scored_accounts:
            standings.append(
                SimpleNamespace(
                    account_id=account.id,
                    name=account.name,
                    oauth_id=account.oauth_id,
                    bracket_name=account.bracket.name if account.bracket else None,
                    score=0,
                    hidden=account.hidden,
                )
            )

    account_column = Solves.team_id if teams_mode else Solves.user_id
    solve_counts = dict(
        db.session.query(account_column, db.func.count(Solves.id))
        .group_by(account_column)
        .all()
    )
    user_solve_counts = dict(
        db.session.query(Solves.user_id, db.func.count(Solves.id))
        .group_by(Solves.user_id)
        .all()
    )

    if teams_mode:
        scored_users = {standing.user_id for standing in user_standings}
        for user in Users.query.order_by(Users.name.asc()).all():
            if user.id not in scored_users:
                user_standings.append(
                    SimpleNamespace(
                        user_id=user.id,
                        name=user.name,
                        oauth_id=user.oauth_id,
                        bracket_name=user.bracket.name if user.bracket else None,
                        score=0,
                        hidden=user.hidden,
                    )
                )

    return render_template(
        "admin/scoreboard.html",
        standings=standings,
        user_standings=user_standings,
        solve_counts=solve_counts,
        user_solve_counts=user_solve_counts,
    )
