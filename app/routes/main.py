from flask import Blueprint
from flask_login import login_required, current_user
from flask_wtf.csrf import generate_csrf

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