
from flask import (
    Blueprint,
    render_template,
    redirect,
    url_for,
    flash,
    request
)
from sqlalchemy import or_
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

    # Available complaint categories
    categories = [
        "Sanitation and Garbage",
        "Road Maintenance",
        "Electricity and Street Lights",
        "Water Supply",
        "Drainage and Sewage",
        "Public Infrastructure",
        "Other"
    ]

    # Available complaint statuses
    statuses = [
        "Submitted",
        "In Progress",
        "Resolved"
    ]

    # Read search and filter values from URL
    search_query = request.args.get("q", "").strip()
    selected_status = request.args.get("status", "").strip()
    selected_category = request.args.get("category", "").strip()

    # Start with all complaints
    query = Complaint.query

    # Search by title or tracking code
    if search_query:
        search_term = f"%{search_query}%"

        query = query.filter(
            or_(
                Complaint.title.ilike(search_term),
                Complaint.tracking_code.ilike(search_term)
            )
        )

    # Filter by status
    if selected_status in statuses:
        query = query.filter_by(status=selected_status)
    else:
        selected_status = ""

    # Filter by category
    if selected_category in categories:
        query = query.filter_by(category=selected_category)
    else:
        selected_category = ""

    # Display newest complaints first
    complaints = query.order_by(
        Complaint.created_at.desc()
    ).all()

    return render_template(
        "admin_complaints.html",
        complaints=complaints,
        categories=categories,
        statuses=statuses,
        search_query=search_query,
        selected_status=selected_status,
        selected_category=selected_category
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
