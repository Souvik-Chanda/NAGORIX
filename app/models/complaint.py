
from datetime import datetime, timezone

from app.extensions import db


class Complaint(db.Model):

    __tablename__ = "complaints"

    id = db.Column(db.Integer, primary_key=True)

    tracking_code = db.Column(
        db.String(20),
        unique=True,
        nullable=False,
        index=True
    )

    title = db.Column(
        db.String(150),
        nullable=False
    )

    description = db.Column(
        db.Text,
        nullable=False
    )

    location = db.Column(
        db.String(200),
        nullable=False
    )

    category = db.Column(
        db.String(50),
        default="Other"
    )

    status = db.Column(
        db.String(30),
        default="Submitted",
        nullable=False
    )

    created_at = db.Column(
        db.DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc)
    )

    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        nullable=False
    )
    assigned_to = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        nullable=True
    )

    user = db.relationship(
        "User",
        foreign_keys=[user_id],
        backref=db.backref("complaints", lazy=True)
    )

    assigned_staff = db.relationship(
        "User",
        foreign_keys=[assigned_to],
        backref="assigned_complaints"
    )

    history = db.relationship(
        "ComplaintHistory",
        back_populates="complaint",
        cascade="all, delete-orphan",
        order_by="ComplaintHistory.created_at"
    )

    def __repr__(self):
        return f"<Complaint {self.tracking_code}>"

   