from flask_login import login_required, current_user

from flask import (
    Blueprint, request, redirect, url_for,
    flash, render_template
)
from app.extensions import db
from app.models import Complaint, ComplaintHistory
import secrets

main_bp = Blueprint("main", __name__)




@main_bp.route("/")
@login_required
def home():

    if current_user.role == "admin":
        return redirect(url_for("admin.dashboard"))

    elif current_user.role == "staff":
        return redirect(url_for("staff.dashboard"))

    elif current_user.role == "citizen":
        return render_template("citizen_dashboard.html")

    return "Invalid user role!", 403


@main_bp.route("/complaints/new", methods=["GET", "POST"])
@login_required
def submit_complaint():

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

    if request.method == "POST":

        title = request.form.get("title", "").strip()
        description = request.form.get("description", "").strip()
        location = request.form.get("location", "").strip()
        category = request.form.get("category", "").strip()

        # Basic validation
        if not title or not description or not location or not category:
            flash("Please fill in all required fields.", "danger")
            return render_template(
                "submit_complaint.html",
                categories=categories
            )

        # Validate category
        if category not in categories:
            flash("Please select a valid complaint category.", "danger")
            return render_template(
                "submit_complaint.html",
                categories=categories
            )

        # Generate a unique tracking code
        tracking_code = "NAG-" + secrets.token_hex(4).upper()

        complaint = Complaint(
            tracking_code=tracking_code,
            title=title,
            description=description,
            location=location,
            category=category,
            user_id=current_user.id
        )

        # Save the complaint first
        db.session.add(complaint)
        db.session.flush()

        # Create the first history record
        history = ComplaintHistory(
            complaint=complaint,
            old_status=None,
            new_status=complaint.status,
            note="Complaint registered successfully.",
            changed_by=current_user.id
        )

        db.session.add(history)

        # Save both records
        db.session.commit()

        flash(
            f"Complaint submitted successfully! Your tracking ID is {tracking_code}",
            "success"
        )

        return redirect(url_for("main.my_complaints"))

    return render_template(
        "submit_complaint.html",
        categories=categories
    )

@main_bp.route("/my-complaints")
@login_required
def my_complaints():

    complaints = Complaint.query.filter_by(
        user_id=current_user.id
    ).order_by(
        Complaint.created_at.desc()
    ).all()

    return render_template(
        "my_complaints.html",
        complaints=complaints
    )