
from flask import Blueprint, render_template
from flask_login import login_required, current_user


staff_bp = Blueprint("staff", __name__, url_prefix="/staff")


@staff_bp.route("/dashboard")
@login_required
def dashboard():

    if current_user.role != "staff":
        return "Access Denied: Staff only!", 403

    return render_template("staff_dashboard.html")
