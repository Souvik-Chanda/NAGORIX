from flask import Flask
from config import Config

from .extensions import db, login_manager, csrf
from .routes.main import main_bp
from .models import User, Complaint, ComplaintHistory
from .routes.auth import auth_bp
from .routes.admin import admin_bp
from .routes.staff import staff_bp

def create_app():

    app = Flask(__name__)

    app.config.from_object(Config)

    db.init_app(app)
    login_manager.init_app(app)
    csrf.init_app(app)

    login_manager.login_view = "auth.login"

    @login_manager.user_loader
    def load_user(user_id):
        return db.session.get(User, int(user_id))

    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp, url_prefix="/auth")
    app.register_blueprint(admin_bp)
    app.register_blueprint(staff_bp)
    return app