from app import create_app
from app.models import User

app = create_app()

with app.app_context():

    user = User(
        full_name="Test Citizen",
        email="citizen@example.com",
        role="citizen"
    )

    user.set_password("TestPassword123")

    print("Name:", user.full_name)
    print("Email:", user.email)
    print("Role:", user.role)

    print(
        "Correct password:",
        user.check_password("TestPassword123")
    )

    print(
        "Wrong password:",
        user.check_password("WrongPassword")
    )

    print("Stored password hash:", user.password_hash)