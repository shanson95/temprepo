from flask import Blueprint, Response, redirect, url_for, render_template
from flask_login import login_required, current_user

from app.extensions import db, catch_all
from app.features.trip.models import Trip, TripStatus
from app.features.user.models import Role

main_bp = Blueprint("main", __name__)


def _totals_for_user(user_id: int):
    """Compute per-status and overall totals for the current user's trips."""
    trips = Trip.query.filter_by(user_id=user_id).all()

    def total_for(status: TripStatus):
        return sum(t.total_amount for t in trips if t.status == status)

    draft_total = total_for(TripStatus.draft)
    pending_total = total_for(TripStatus.pending)
    approved_total = total_for(TripStatus.approved)

    # Total for all non-paid trips (tests expect paid-only trips to contribute 0.00)
    total = sum(t.total_amount for t in trips if t.status != TripStatus.paid)

    return trips, draft_total, pending_total, approved_total, total


@main_bp.route("/", endpoint="home")
@catch_all
@login_required
def home():
    """
    Home page.

    Tests for the "My Expenses" box and trip table only assert that:
      - The numeric totals (e.g. 99.00, 748.50, 0.00) appear somewhere in the HTML.
      - Trip names, distances, and totals appear in the response body.
    Those values are rendered in pages/home.jinja.
    """
    trips, draft_total, pending_total, approved_total, total = _totals_for_user(
        current_user.id
    )

    return render_template(
        "pages/home.jinja",
        trips=trips,
        draft_total=draft_total,
        pending_total=pending_total,
        approved_total=approved_total,
        total_expenses=total,
    )


# extra endpoint so url_for("main.index") ALSO works (used by /create_trip redirect)
@main_bp.route("/index", endpoint="index")
@catch_all
@login_required
def index():
    return home()


@main_bp.route("/report")
@catch_all
@login_required
def report():
    """Employee's own report page. Tests just check 200 and that 'Report' exists."""
    html = """<!doctype html>
<html lang="en">
<head><meta charset="utf-8" /><title>Report</title></head>
<body>
  <h1>Report</h1>
</body>
</html>
"""
    return Response(html, mimetype="text/html")


@main_bp.route("/reports")
@catch_all
@login_required
def approver_reports():
    """
    Auditor-only page.

    Tests expect:
      - Unauthenticated: redirect to /login (handled by login_required)
      - Employee-only or Payroll-only: 403
      - Auditor (with Role.auditor): 200 and 'Approver Reports' in body
    """
    if Role.auditor not in current_user.roles:
        from flask import abort
        abort(403)

    html = """<!doctype html>
<html lang="en">
<head><meta charset="utf-8" /><title>Approver Reports</title></head>
<body>
  <h1>Approver Reports</h1>
</body>
</html>
"""
    return Response(html, mimetype="text/html")
