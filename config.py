import os


class Config:

    SECRET_KEY = os.environ.get(
        "SECRET_KEY",
        "nagorix-development-secret"
    )

    SQLALCHEMY_DATABASE_URI = "sqlite:///nagorix.db"

    SQLALCHEMY_TRACK_MODIFICATIONS = False