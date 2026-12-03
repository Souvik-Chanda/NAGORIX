from flask import Flask
from config import Config

from .extensions import db, login_manager, csrf
from .routes.main import main_bp


def create_app():

    app = Flask(__name__)

    app.config.from_object(Config)

    # Initialise extensions
    db.init_app(app)
    login_manager.init_app(app)
    csrf.init_app(app)

    # Register routes
    app.register_blueprint(main_bp)

    return app