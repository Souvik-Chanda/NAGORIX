from flask_login import login_required, current_user
from flask_wtf.csrf import generate_csrf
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
    return f"""
        <h1>Welcome to NAGORIX!</h1>

        <h3>Smart Civic Issue Reporting Platform</h3>

        <h2>Let's Grow Together.</h2>
        <h3>Every Voice Matters.</h3>

        <hr>

        <h2>Hello, {current_user.full_name}!</h2>

        <p>You are successfully logged in.</p>

        <form action="/auth/logout" method="POST">
            <input
                type="hidden"
                name="csrf_token"
                value="{generate_csrf()}"
            >
            <button type="submit">Logout</button>
        </form>
    """

@main_bp.route("/complaints/new", methods=["GET", "POST"])
@login_required
def submit_complaint():

    if request.method == "POST":

        title = request.form.get("title", "").strip()
        description = request.form.get("description", "").strip()
        location = request.form.get("location", "").strip()

        # Basic validation
        if not title or not description or not location:
            flash("Please fill in all required fields.", "error")
            return redirect(url_for("main.submit_complaint"))

        # Generate a unique tracking code
        tracking_code = "NAG-" + secrets.token_hex(4).upper()

        complaint = Complaint(
            tracking_code=tracking_code,
            title=title,
            description=description,
            location=location,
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
      

       

    return render_template("submit_complaint.html")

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