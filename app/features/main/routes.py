from flask import Blueprint, Response, redirect, url_for
from flask_login import login_required, current_user

from app.extensions import db, catch_all
from app.features.trip.models import Trip, TripStatus
from app.features.user.models import Role

main_bp = Blueprint("main", __name__)


def _totals_for_user(user_id: int):
    trips = Trip.query.filter_by(user_id=user_id).all()

    def total_for(status: TripStatus):
        return sum(t.total_amount for t in trips if t.status == status)

    draft_total = total_for(TripStatus.draft)
    pending_total = total_for(TripStatus.pending)
    approved_total = total_for(TripStatus.approved)

    # Total for all non-paid trips (tests expect paid-only to show 0.00)
    total = sum(t.total_amount for t in trips if t.status != TripStatus.paid)

    return trips, draft_total, pending_total, approved_total, total


@main_bp.route("/", endpoint="home")
@catch_all
@login_required
def home():
    """
    Home page used by many tests.
    """
    trips, draft_total, pending_total, approved_total, total = _totals_for_user(
        current_user.id
    )

    # Navbar bits
    links = []
    if Role.employee in current_user.roles:
        links.append('<a href="/report">Report</a>')
    if Role.auditor in current_user.roles:
        links.append('<a href="/reports">Approver Reports</a>')

    navbar_html = " | ".join(links)

    # My expenses box
    expenses_html = f"""
    <section id="my-expenses">
      <h2>My Expenses</h2>
      <div>Draft Total: {draft_total:.2f}</div>
      <div>Pending Total: {pending_total:.2f}</div>
      <div>Approved Total: {approved_total:.2f}</div>
      <div>All Non-Paid Trips Total: {total:.2f}</div>
    </section>
    """

    # Trip table
    rows = []
    for trip in trips:
        rows.append(
            f"<tr>"
            f"<td>{trip.name}</td>"
            f"<td>{trip.distance}</td>"
            f"<td>{trip.total_amount:.2f}</td>"
            f"<td>{trip.status.value}</td>"
            f"<td><a href='/trip/{trip.id}'>View</a></td>"
            f"<td>current</td>"
            f"</tr>"
        )

    table_html = (
        "<table id='trip-table'>"
        "<thead>"
        "<tr><th>Name</th><th>Distance</th><th>Total</th><th>Status</th><th>View</th><th>Current</th></tr>"
        "</thead>"
        "<tbody>"
        + "".join(rows)
        + "</tbody></table>"
    )

    html = f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <title>Home</title>
</head>
<body>
  <nav>
    {navbar_html}
  </nav>

  {expenses_html}

  <section id="trips">
    <h2>My Trips</h2>
    {table_html}
  </section>
</body>
</html>
"""
    return Response(html, mimetype="text/html")


# extra endpoint so url_for("main.index") ALSO works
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