from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash

from extensions import db



class User(db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)

    # Personal details
    phone = db.Column(db.String(20), nullable=True)
    date_of_birth = db.Column(db.Date, nullable=True)
    gender = db.Column(db.String(20), nullable=True)
    address = db.Column(db.Text, nullable=True)
    emergency_contact = db.Column(db.String(20), nullable=True)

    role = db.Column(db.String(20), nullable=False, default="Trekker")
    is_active = db.Column(db.Boolean, nullable=False, default=True)
    created_at = db.Column(
        db.DateTime, nullable=False, default=datetime.utcnow
    )

    def set_password(self, password):
        self.password_hash = generate_password_hash(
            password,
            method="pbkdf2:sha256"
        )

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    
class Trek(db.Model):
    __tablename__ = "treks"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(150), nullable=False)
    location = db.Column(db.String(200), nullable=False)

    difficulty = db.Column(db.String(20), nullable=False)
    duration = db.Column(db.Integer, nullable=False)

    available_slots = db.Column(db.Integer, nullable=False)

    assigned_staff_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        nullable=True
    )

    status = db.Column(
        db.String(20),
        nullable=False,
        default="Pending"
    )
    
    progress = db.Column(
        db.String(20),
        nullable=False,
        default="Not Started"
    )

    start_date = db.Column(db.Date, nullable=False)
    end_date = db.Column(db.Date, nullable=False)

    assigned_staff = db.relationship(
        "User",
        foreign_keys=[assigned_staff_id],
        backref="assigned_treks"
    )

    __table_args__ = (
        db.CheckConstraint(
            "difficulty IN ('Easy', 'Moderate', 'Hard')",
            name="check_trek_difficulty"
        ),
        db.CheckConstraint(
            "status IN ('Pending', 'Approved', 'Open', 'Closed', 'Completed')",
            name="check_trek_status"
        ),
        
        db.CheckConstraint(
            "progress IN ('Not Started', 'Started', 'Ongoing', 'Completed')",
            name="check_trek_progress"
        ),
        db.CheckConstraint(
            "duration > 0",
            name="check_trek_duration"
        ),
        db.CheckConstraint(
            "available_slots >= 0",
            name="check_trek_available_slots"
        ),
        db.CheckConstraint(
            "end_date >= start_date",
            name="check_trek_dates"
        ),
    )
    
class Booking(db.Model):
    __tablename__ = "bookings"

    id = db.Column(db.Integer, primary_key=True)

    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        nullable=False
    )

    trek_id = db.Column(
        db.Integer,
        db.ForeignKey("treks.id"),
        nullable=False
    )

    booking_status = db.Column(
        db.String(20),
        nullable=False,
        default="Booked"
    )

    booking_date = db.Column(
        db.DateTime,
        nullable=False,
        default=datetime.utcnow
    )

    payment_status = db.Column(
        db.String(20),
        nullable=False,
        default="Pending"
    )

    user = db.relationship(
        "User",
        backref="bookings"
    )

    trek = db.relationship(
        "Trek",
        backref="bookings"
    )

    __table_args__ = (
        db.CheckConstraint(
            "booking_status IN ('Booked', 'Cancelled', 'Completed')",
            name="check_booking_status"
        ),
        db.CheckConstraint(
            "payment_status IN ('Pending', 'Paid', 'Failed', 'Refunded')",
            name="check_payment_status"
        ),
    )    

class StaffProfile(db.Model):
    __tablename__ = "staff_profiles"

    id = db.Column(db.Integer, primary_key=True)

    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        nullable=False,
        unique=True
    )

    phone = db.Column(db.String(20), nullable=True)
    experience_years = db.Column(db.Integer, nullable=False, default=0)
    specialization = db.Column(db.String(150), nullable=True)

    user = db.relationship(
        "User",
        backref=db.backref("staff_profile", uselist=False)
    )

    __table_args__ = (
        db.CheckConstraint(
            "experience_years >= 0",
            name="check_staff_experience"
        ),
    )
    
    
    