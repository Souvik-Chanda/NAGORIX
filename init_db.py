from app import create_app
from app.extensions import db

# Import models so SQLAlchemy knows which tables to create
from app.models import User, Complaint, ComplaintHistory

app = create_app()

with app.app_context():

    db.create_all()

    print("Nagorix database created successfully!")
    print("Users and Complaints tables are ready.")