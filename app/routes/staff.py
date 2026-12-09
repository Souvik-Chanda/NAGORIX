
from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    url_for,
    flash
)

from flask_login import login_required, current_user

from app.extensions import db
from app.models.complaint import Complaint
from app.models.history import ComplaintHistory


staff_bp = Blueprint("staff", __name__, url_prefix="/staff")


@staff_bp.route("/dashboard")
@login_required
def dashboard():

    if current_user.role != "staff":
        return "Access Denied: Staff only!", 403

    assigned_complaints = Complaint.query.filter_by(
        assigned_to=current_user.id
    ).order_by(
        Complaint.created_at.desc()
    ).all()

    return render_template(
        "staff_dashboard.html",
        complaints=assigned_complaints
    )


@staff_bp.route(
    "/complaints/<int:complaint_id>/update-status",
    methods=["POST"]
)
@login_required
def update_status(complaint_id):

    if current_user.role != "staff":
        return "Access Denied: Staff only!", 403

    complaint = Complaint.query.get_or_404(complaint_id)

    # Make sure this complaint belongs to the logged-in staff member
    if complaint.assigned_to != current_user.id:
        return "You are not authorized to update this complaint.", 403

    new_status = request.form.get("status")
    note = request.form.get("note", "").strip()

    allowed_statuses = [
        "In Progress",
        "Resolved"
    ]

    if new_status not in allowed_statuses:
        flash("Invalid complaint status.", "danger")
        return redirect(url_for("staff.dashboard"))

    old_status = complaint.status

    if old_status == new_status:
        flash("The complaint already has this status.", "warning")
        return redirect(url_for("staff.dashboard"))

    complaint.status = new_status

    history = ComplaintHistory(
        complaint=complaint,
        old_status=old_status,
        new_status=new_status,
        note=note or f"Status updated to {new_status}.",
        changed_by=current_user.id
    )

    db.session.add(history)
    db.session.commit()

    flash("Complaint status updated successfully!", "success")

    return redirect(url_for("staff.dashboard"))
