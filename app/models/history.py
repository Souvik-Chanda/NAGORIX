
from datetime import datetime, timezone

from app.extensions import db


class ComplaintHistory(db.Model):

    __tablename__ = "complaint_history"

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    complaint_id = db.Column(
        db.Integer,
        db.ForeignKey("complaints.id"),
        nullable=False
    )

    old_status = db.Column(
        db.String(30),
        nullable=True
    )

    new_status = db.Column(
        db.String(30),
        nullable=False
    )

    note = db.Column(
        db.Text,
        nullable=True
    )

    changed_by = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        nullable=False
    )

    created_at = db.Column(
        db.DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    complaint = db.relationship(
        "Complaint",
        back_populates="history"
    )

    def __repr__(self):
        return f"<ComplaintHistory {self.id}: {self.new_status}>"
