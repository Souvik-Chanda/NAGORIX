
from flask import (
    Blueprint,
    render_template,
    redirect,
    url_for,
    flash,
    request
)

from flask_login import login_required, current_user

from app.extensions import db
from app.models.complaint import Complaint
from app.models.user import User


admin_bp = Blueprint("admin", __name__, url_prefix="/admin")



@admin_bp.route("/dashboard")
@login_required
def dashboard():

    if current_user.role != "admin":
        return "Access Denied: Admins only!", 403

    total_complaints = Complaint.query.count()

    submitted_complaints = Complaint.query.filter_by(
        status="Submitted"
    ).count()

    in_progress_complaints = Complaint.query.filter_by(
        status="In Progress"
    ).count()

    resolved_complaints = Complaint.query.filter_by(
        status="Resolved"
    ).count()

    total_staff = User.query.filter_by(
        role="staff",
        is_active=True
    ).count()

    return render_template(
        "admin_dashboard.html",
        total_complaints=total_complaints,
        submitted_complaints=submitted_complaints,
        in_progress_complaints=in_progress_complaints,
        resolved_complaints=resolved_complaints,
        total_staff=total_staff
    )
@admin_bp.route("/complaints")
@login_required
def all_complaints():

    if current_user.role != "admin":
        return "Access Denied: Admins only!", 403

    complaints = Complaint.query.order_by(
        Complaint.created_at.desc()
    ).all()

    return render_template(
        "admin_complaints.html",
        complaints=complaints
    )


@admin_bp.route("/complaints/<int:complaint_id>")
@login_required
def complaint_details(complaint_id):

    if current_user.role != "admin":
        return "Access Denied: Admins only!", 403

    complaint = Complaint.query.get_or_404(complaint_id)

    staff_members = User.query.filter_by(
        role="staff",
        is_active=True
    ).order_by(User.full_name).all()

    return render_template(
        "admin_complaint_details.html",
        complaint=complaint,
        staff_members=staff_members
    )


@admin_bp.route(
    "/complaints/<int:complaint_id>/assign",
    methods=["POST"]
)
@login_required
def assign_complaint(complaint_id):

    if current_user.role != "admin":
        return "Access Denied: Admins only!", 403

    complaint = Complaint.query.get_or_404(complaint_id)

    staff_id = request.form.get("staff_id", type=int)

    if not staff_id:
        flash("Please select a Staff member.", "danger")
        return redirect(
            url_for("admin.complaint_details",
                    complaint_id=complaint.id)
        )

    staff_member = User.query.filter_by(
        id=staff_id,
        role="staff",
        is_active=True
    ).first()

    if not staff_member:
        flash("Invalid Staff member selected.", "danger")
        return redirect(
            url_for("admin.complaint_details",
                    complaint_id=complaint.id)
        )

    complaint.assigned_to = staff_member.id

    db.session.commit()

    flash(
        f"Complaint assigned to {staff_member.full_name} successfully!",
        "success"
    )

    return redirect(
        url_for("admin.complaint_details",
                complaint_id=complaint.id)
    )
