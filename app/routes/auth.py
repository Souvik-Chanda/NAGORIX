from flask import Blueprint, render_template, redirect, url_for, flash


from flask_login import login_user, logout_user, login_required
from flask_wtf import FlaskForm

from wtforms import StringField, PasswordField, SubmitField
from wtforms.validators import DataRequired, Email, Length, EqualTo

from app.extensions import db
from app.models import User


auth_bp = Blueprint("auth", __name__)


class RegistrationForm(FlaskForm):

    full_name = StringField(
        "Full Name",
        validators=[DataRequired(), Length(min=3, max=100)]
    )

    email = StringField(
        "Email",
        validators=[DataRequired(), Email()]
    )

    password = PasswordField(
        "Password",
        validators=[DataRequired(), Length(min=8)]
    )

    confirm_password = PasswordField(
        "Confirm Password",
        validators=[
            DataRequired(),
            EqualTo("password", message="Passwords must match.")
        ]
    )

    submit = SubmitField("Create Account")


class LoginForm(FlaskForm):

    email = StringField(
        "Email",
        validators=[DataRequired(), Email()]
    )

    password = PasswordField(
        "Password",
        validators=[DataRequired()]
    )

    submit = SubmitField("Login")

@auth_bp.route("/register", methods=["GET", "POST"])
def register():

    form = RegistrationForm()

    if form.validate_on_submit():

        email = form.email.data.strip().lower()

        # Check whether the email already exists
        existing_user = User.query.filter_by(email=email).first()

        if existing_user:
            flash("This email is already registered.", "danger")
            return redirect(url_for("auth.register"))

        # Create a new citizen
        user = User(
            full_name=form.full_name.data.strip(),
            email=email,
            role="citizen"
        )

        # Hash the password
        user.set_password(form.password.data)

        # Save user to database
        db.session.add(user)
        db.session.commit()

        flash("Registration successful! Please log in.", "success")

        return redirect(url_for("auth.login"))
    
    return render_template("register.html", form=form)

@auth_bp.route("/login", methods=["GET", "POST"])
def login():

    form = LoginForm()

    if form.validate_on_submit():

        email = form.email.data.strip().lower()

        user = User.query.filter_by(email=email).first()

        if user and user.check_password(form.password.data):

            if not user.is_active:
                flash("Your account is inactive.", "danger")
                return redirect(url_for("auth.login"))

            
            login_user(user)

            flash("Login successful! Welcome to Nagorix.", "success")

            if user.role == "admin":
                return redirect(url_for("admin.dashboard"))

            elif user.role == "staff":
                return redirect(url_for("staff.dashboard"))

            else:
                return redirect(url_for("main.home"))

        flash("Invalid email or password.", "danger")

    return render_template("login.html", form=form)

@auth_bp.route("/logout", methods=["POST"])
@login_required
def logout():

    logout_user()

    flash("You have been logged out.", "success")

    return redirect(url_for("auth.login"))   