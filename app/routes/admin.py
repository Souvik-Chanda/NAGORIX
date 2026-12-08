from flask import abort
from flask import Blueprint, render_template
from flask_login import login_required, current_user

from app.models.complaint import Complaint


admin_bp = Blueprint("admin", __name__, url_prefix="/admin")


@admin_bp.route("/dashboard")
@login_required
def dashboard():

    if current_user.role != "admin":
        return "Access Denied: Admins only!", 403

    return render_template("admin_dashboard.html")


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

    return render_template(
        "admin_complaint_details.html",
        complaint=complaint
    )
