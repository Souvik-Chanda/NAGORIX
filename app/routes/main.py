from flask import Blueprint

main_bp = Blueprint("main", __name__)


@main_bp.route("/")
def home():
    return """
    <h1>Welcome to NAGORIX!</h1>
    <h3>Smart Civic Issue Reporting Platform</h3>
    <h2>Let's Grow Together.</h2>
    <h3>Every Voice Matters.</h3>
    """