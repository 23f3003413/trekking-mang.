
from flask import Blueprint, jsonify, request, session
from decorators import role_required
from models import Trek, Booking, User, StaffProfile
from extensions import db
from datetime import date
from cache_service import (
    make_trek_cache_key,
    get_cached_data,
    set_cached_data,
    invalidate_trek_cache
)

api_bp = Blueprint("api", __name__)


# ---------------- COMMON FUNCTIONS ----------------

def get_staff_trek(trek_id):
    return Trek.query.filter_by(
        id=trek_id,
        assigned_staff_id=session["user_id"]
    ).first()


def serialize_trek(trek):
    return {
        "id": trek.id,
        "name": trek.name,
        "location": trek.location,
        "difficulty": trek.difficulty,
        "duration": trek.duration,
        "available_slots": trek.available_slots,
        "status": trek.status,
        "progress": trek.progress,
        "start_date": trek.start_date.isoformat(),
        "end_date": trek.end_date.isoformat()
    }


def serialize_booking(booking):
    return {
        "id": booking.id,
        "trek_id": booking.trek_id,
        "trek_name": booking.trek.name,
        "location": booking.trek.location,
        "trek_status": booking.trek.status,
        "trek_progress": booking.trek.progress,
        "start_date": (
            booking.trek.start_date.isoformat()
            if booking.trek.start_date else None
        ),
        "end_date": (
            booking.trek.end_date.isoformat()
            if booking.trek.end_date else None
        ),
        "booking_status": booking.booking_status,
        "payment_status": booking.payment_status,
        "booking_date": (
            booking.booking_date.isoformat()
            if booking.booking_date else None
        )
    }


# ---------------- STAFF APIs (M4) ----------------

# Staff Dashboard
@api_bp.route("/staff/dashboard", methods=["GET"])
@role_required("Trek Staff")
def staff_dashboard():

    staff_id = session["user_id"]

    treks = Trek.query.filter_by(
        assigned_staff_id=staff_id
    ).all()

    trek_ids = [trek.id for trek in treks]

    registered_trekkers = Booking.query.filter(
        Booking.trek_id.in_(trek_ids),
        Booking.booking_status == "Booked"
    ).count() if trek_ids else 0

    return jsonify({
        "assigned_treks": len(treks),
        "registered_trekkers": registered_trekkers,
        "treks": [serialize_trek(trek) for trek in treks]
    })


# View Assigned Treks
@api_bp.route("/staff/treks", methods=["GET"])
@role_required("Trek Staff")
def staff_treks():

    treks = Trek.query.filter_by(
        assigned_staff_id=session["user_id"]
    ).all()

    return jsonify([serialize_trek(trek) for trek in treks])


# View Participants
@api_bp.route("/staff/treks/<int:trek_id>/participants", methods=["GET"])
@role_required("Trek Staff")
def staff_participants(trek_id):

    trek = get_staff_trek(trek_id)

    if not trek:
        return jsonify({"error": "Trek not found"}), 404

    bookings = Booking.query.filter_by(
        trek_id=trek_id,
        booking_status="Booked"
    ).all()

    participants = []

    for booking in bookings:
        participants.append({
            "booking_id": booking.id,
            "user_id": booking.user_id,
            "name": booking.user.name,
            "email": booking.user.email,
            "booking_date": booking.booking_date.isoformat()
        })

    return jsonify({
        "trek_name": trek.name,
        "participants": participants
    })


# Update Available Slots
@api_bp.route("/staff/treks/<int:trek_id>/slots", methods=["PUT"])
@role_required("Trek Staff")
def update_trek_slots(trek_id):

    trek = get_staff_trek(trek_id)

    if not trek:
        return jsonify({"error": "Trek not found"}), 404

    data = request.get_json(silent=True) or {}
    slots = data.get("available_slots")

    if (
        isinstance(slots, bool)
        or not isinstance(slots, int)
        or slots < 0
    ):
        return jsonify({
            "error": "Available slots must be a non-negative integer"
        }), 400

    trek.available_slots = slots
    db.session.commit()
    invalidate_trek_cache()

    return jsonify({
        "message": "Available slots updated successfully",
        "available_slots": trek.available_slots
    })


# Update Trek Status
@api_bp.route("/staff/treks/<int:trek_id>/status", methods=["PUT"])
@role_required("Trek Staff")
def update_trek_status(trek_id):

    trek = get_staff_trek(trek_id)

    if not trek:
        return jsonify({"error": "Trek not found"}), 404

    data = request.get_json(silent=True) or {}
    status = data.get("status")

    if status not in ["Open", "Closed"]:
        return jsonify({
            "error": "Status must be Open or Closed"
        }), 400

    trek.status = status
    db.session.commit()
    invalidate_trek_cache()

    return jsonify({
        "message": "Trek status updated successfully",
        "status": trek.status
    })


# Update Trek Progress
@api_bp.route("/staff/treks/<int:trek_id>/progress", methods=["PUT"])
@role_required("Trek Staff")
def update_trek_progress(trek_id):

    trek = get_staff_trek(trek_id)

    if not trek:
        return jsonify({"error": "Trek not found"}), 404

    data = request.get_json(silent=True) or {}
    progress = data.get("progress")

    valid_progress = [
        "Not Started",
        "Started",
        "Ongoing",
        "Completed"
    ]

    if progress not in valid_progress:
        return jsonify({"error": "Invalid trek progress"}), 400

    # A completed trek cannot be reopened.
    if trek.status == "Completed" and progress != "Completed":
        return jsonify({
            "error": "A completed trek cannot be reopened"
        }), 400

    # Do not complete a trek before its end date.
    if progress == "Completed" and trek.end_date > date.today():
        return jsonify({
            "error": "A trek cannot be completed before its end date"
        }), 400

    try:
        trek.progress = progress

        if progress == "Completed":
            trek.status = "Completed"

            # Complete only active bookings for this trek.
            Booking.query.filter_by(
                trek_id=trek.id,
                booking_status="Booked"
            ).update(
                {"booking_status": "Completed"},
                synchronize_session=False
            )

        db.session.commit()
        invalidate_trek_cache()

    except Exception:
        db.session.rollback()
        return jsonify({
            "error": "Could not update trek progress"
        }), 500

    return jsonify({
        "message": "Trek progress updated successfully",
        "progress": trek.progress,
        "status": trek.status
    }), 200


# ---------------- STAFF PROFILE APIs ----------------

def serialize_staff_profile(user, profile):
    today = date.today()

    age = None
    if user.date_of_birth:
        age = (
            today.year - user.date_of_birth.year
            - (
                (today.month, today.day)
                < (user.date_of_birth.month, user.date_of_birth.day)
            )
        )

    return {
        "id": user.id,
        "name": user.name,
        "email": user.email,
        "phone": profile.phone,
        "date_of_birth": (
            user.date_of_birth.isoformat()
            if user.date_of_birth else None
        ),
        "age": age,
        "experience_years": profile.experience_years,
        "specialization": profile.specialization,
        "role": user.role
    }


# Get Staff Profile
@api_bp.route("/staff/profile", methods=["GET"])
@role_required("Trek Staff")
def get_staff_profile():

    user = db.session.get(User, session["user_id"])

    if not user:
        return jsonify({"error": "User not found"}), 404

    profile = StaffProfile.query.filter_by(
        user_id=user.id
    ).first()

    if not profile:
        return jsonify({"error": "Staff profile not found"}), 404

    return jsonify(serialize_staff_profile(user, profile)), 200


# Update Staff Profile
@api_bp.route("/staff/profile", methods=["PUT"])
@role_required("Trek Staff")
def update_staff_profile():

    data = request.get_json(silent=True)

    if not isinstance(data, dict) or not data:
        return jsonify({
            "error": "Profile update data is required"
        }), 400

    allowed_fields = {
        "phone",
        "date_of_birth",
        "experience_years",
        "specialization",
        "current_password",
        "new_password"
    }

    if not set(data).issubset(allowed_fields):
        return jsonify({
            "error": "Unknown or unsupported field"
        }), 400

    user = db.session.get(User, session["user_id"])

    if not user:
        return jsonify({"error": "User not found"}), 404

    profile = StaffProfile.query.filter_by(
        user_id=user.id
    ).first()

    if not profile:
        return jsonify({"error": "Staff profile not found"}), 404

    # Update phone
    if "phone" in data:
        phone = data["phone"]

        if phone is not None and not isinstance(phone, str):
            return jsonify({"error": "Invalid phone number"}), 400

        profile.phone = (
            phone.strip() if phone and phone.strip() else None
        )

    # Update date of birth
    if "date_of_birth" in data:
        dob = data["date_of_birth"]

        if dob is None or dob == "":
            user.date_of_birth = None
        else:
            if not isinstance(dob, str):
                return jsonify({
                    "error": "Invalid date of birth"
                }), 400

            try:
                parsed_dob = date.fromisoformat(dob)
            except ValueError:
                return jsonify({
                    "error": "Date of birth must be in YYYY-MM-DD format"
                }), 400

            if parsed_dob > date.today():
                return jsonify({
                    "error": "Date of birth cannot be in the future"
                }), 400

            user.date_of_birth = parsed_dob

    # Update experience
    if "experience_years" in data:
        experience = data["experience_years"]

        if (
            isinstance(experience, bool)
            or not isinstance(experience, int)
            or experience < 0
        ):
            return jsonify({
                "error": "Experience must be a non-negative integer"
            }), 400

        profile.experience_years = experience

    # Update specialization
    if "specialization" in data:
        specialization = data["specialization"]

        if specialization is not None and not isinstance(specialization, str):
            return jsonify({
                "error": "Invalid specialization"
            }), 400

        profile.specialization = (
            specialization.strip()
            if specialization and specialization.strip()
            else None
        )

    # Change password
    current_password = data.get("current_password")
    new_password = data.get("new_password")

    if current_password is not None or new_password is not None:

        if not isinstance(current_password, str) or not current_password:
            return jsonify({
                "error": "Current password is required"
            }), 400

        if not isinstance(new_password, str) or len(new_password) < 8:
            return jsonify({
                "error": "New password must be at least 8 characters"
            }), 400

        if not user.check_password(current_password):
            return jsonify({
                "error": "Current password is incorrect"
            }), 400

        user.set_password(new_password)

    try:
        db.session.commit()
    except Exception:
        db.session.rollback()
        return jsonify({
            "error": "Profile could not be updated"
        }), 500

    return jsonify({
        "message": "Staff profile updated successfully",
        "user": serialize_staff_profile(user, profile)
    }), 200



# ---------------- TREKKER APIs (M5) ----------------

# Trekker Dashboard
@api_bp.route("/trekker/dashboard", methods=["GET"])
@role_required("Trekker")
def trekker_dashboard():

    user_id = session["user_id"]

    total_bookings = Booking.query.filter_by(
        user_id=user_id
    ).count()

    active_bookings = Booking.query.filter_by(
        user_id=user_id,
        booking_status="Booked"
    ).count()

    available_treks = Trek.query.filter_by(
        status="Open"
    ).filter(
        Trek.available_slots > 0
    ).count()

    recent_bookings = Booking.query.filter_by(
        user_id=user_id
    ).order_by(
        Booking.booking_date.desc()
    ).limit(5).all()

    return jsonify({
        "total_bookings": total_bookings,
        "active_bookings": active_bookings,
        "available_treks": available_treks,
        "recent_bookings": [
            serialize_booking(booking)
            for booking in recent_bookings
        ]
    })


# View and Filter Available Treks
@api_bp.route("/trekker/treks", methods=["GET"])
@role_required("Trekker")
def trekker_treks():
    difficulty = request.args.get("difficulty")
    location = request.args.get("location")
    duration = request.args.get("duration")
    search = request.args.get("search")

    duration_value = None

    if duration:
        try:
            duration_value = int(duration)
            if duration_value <= 0:
                raise ValueError
        except ValueError:
            return jsonify({
                "error": "Duration must be a positive integer"
            }), 400

    # Generate a separate cache key for each filter combination.
    filters = {
        "difficulty": difficulty or "",
        "location": location.strip() if location else "",
        "duration": duration_value or "",
        "search": search.strip() if search else ""
    }

    cache_key = make_trek_cache_key(filters)

    # Check Redis before querying the database.
    cached_treks = get_cached_data(cache_key)

    if cached_treks is not None:
        return jsonify(cached_treks)

    # Cache miss: fetch data from the database.
    treks = Trek.query.filter_by(
        status="Open"
    ).filter(
        Trek.available_slots > 0
    )

    if difficulty:
        treks = treks.filter(
            Trek.difficulty == difficulty
        )

    if location:
        treks = treks.filter(
            Trek.location.ilike(f"%{location.strip()}%")
        )

    if duration_value is not None:
        treks = treks.filter(
            Trek.duration == duration_value
        )

    if search:
        treks = treks.filter(
            Trek.name.ilike(f"%{search.strip()}%")
        )

    treks = treks.order_by(Trek.start_date).all()

    result = [
        serialize_trek(trek)
        for trek in treks
    ]

    # Store the result in Redis.
    set_cached_data(cache_key, result)

    return jsonify(result)



# Book a Trek
@api_bp.route("/trekker/bookings", methods=["POST"])
@role_required("Trekker")
def book_trek():

    data = request.get_json(silent=True) or {}
    trek_id = data.get("trek_id")

    if (
        isinstance(trek_id, bool)
        or not isinstance(trek_id, int)
    ):
        return jsonify({
            "error": "A valid trek_id is required"
        }), 400

    trek = db.session.get(Trek, trek_id)

    if not trek:
        return jsonify({"error": "Trek not found"}), 404

    if trek.status != "Open":
        return jsonify({
            "error": "This trek is not open for booking"
        }), 400

    existing_booking = Booking.query.filter_by(
        user_id=session["user_id"],
        trek_id=trek_id,
        booking_status="Booked"
    ).first()

    if existing_booking:
        return jsonify({
            "error": "You have already booked this trek"
        }), 409

    # Reduce one available slot only if a slot is still available.
    updated_rows = Trek.query.filter(
        Trek.id == trek_id,
        Trek.status == "Open",
        Trek.available_slots > 0
    ).update(
        {
            Trek.available_slots: Trek.available_slots - 1
        },
        synchronize_session=False
    )

    if updated_rows == 0:
        db.session.rollback()
        return jsonify({
            "error": "No available slots for this trek"
        }), 400

    booking = Booking(
        user_id=session["user_id"],
        trek_id=trek_id,
        booking_status="Booked",
        payment_status="Pending"
    )

    try:
        db.session.add(booking)
        db.session.commit()
        invalidate_trek_cache()
    except Exception:
        db.session.rollback()
        return jsonify({
            "error": "Booking could not be completed"
        }), 500

    return jsonify({
        "message": "Trek booked successfully",
        "booking": serialize_booking(booking)
    }), 201


# View Booking History
@api_bp.route("/trekker/bookings", methods=["GET"])
@role_required("Trekker")
def trekker_bookings():

    bookings = Booking.query.filter_by(
        user_id=session["user_id"]
    ).order_by(
        Booking.booking_date.desc()
    ).all()

    return jsonify([
        serialize_booking(booking)
        for booking in bookings
    ])


# Cancel a Trek Booking (M6)
@api_bp.route("/trekker/bookings/<int:booking_id>/cancel", methods=["PUT"])
@role_required("Trekker")
def cancel_booking(booking_id):

    user_id = session["user_id"]

    booking = Booking.query.filter_by(
        id=booking_id,
        user_id=user_id
    ).first()

    if not booking:
        return jsonify({"error": "Booking not found"}), 404

    if booking.booking_status != "Booked":
        return jsonify({
            "error": "Only active bookings can be cancelled"
        }), 400

    try:
        # Change status only if the booking is still active.
        updated_rows = Booking.query.filter_by(
            id=booking_id,
            user_id=user_id,
            booking_status="Booked"
        ).update(
            {"booking_status": "Cancelled"},
            synchronize_session=False
        )

        if updated_rows == 0:
            db.session.rollback()
            return jsonify({
                "error": "Booking is already cancelled or completed"
            }), 409

        # Restore exactly one available slot.
        Trek.query.filter_by(
            id=booking.trek_id
        ).update(
            {
                "available_slots": Trek.available_slots + 1
            },
            synchronize_session=False
        )

        db.session.commit()
        invalidate_trek_cache()

    except Exception:
        db.session.rollback()
        return jsonify({
            "error": "Booking cancellation failed"
        }), 500

    return jsonify({
        "message": "Booking cancelled successfully",
        "booking_id": booking_id,
        "booking_status": "Cancelled"
    }), 200


# ---------------- TREKKER PROFILE APIs ----------------

# Get Trekker Profile
@api_bp.route("/trekker/profile", methods=["GET"])
@role_required("Trekker")
def get_trekker_profile():

    user = db.session.get(User, session["user_id"])

    if not user:
        return jsonify({"error": "User not found"}), 404

    return jsonify({
        "id": user.id,
        "name": user.name,
        "email": user.email,
        "phone": user.phone,
        "date_of_birth": (
            user.date_of_birth.isoformat()
            if user.date_of_birth else None
        ),
        "gender": user.gender,
        "address": user.address,
        "emergency_contact": user.emergency_contact,
        "role": user.role
    }), 200


# Update Trekker Profile
@api_bp.route("/trekker/profile", methods=["PUT"])
@role_required("Trekker")
def update_trekker_profile():

    data = request.get_json(silent=True)

    if not isinstance(data, dict) or not data:
        return jsonify({
            "error": "Profile update data is required"
        }), 400

    allowed_fields = {
        "name", "email", "phone", "date_of_birth",
        "gender", "address", "emergency_contact",
        "current_password", "new_password"
    }

    if not set(data).issubset(allowed_fields):
        return jsonify({
            "error": "Unknown or unsupported field"
        }), 400

    user = db.session.get(User, session["user_id"])

    if not user:
        return jsonify({"error": "User not found"}), 404

    if "name" in data:
        name = data["name"]

        if not isinstance(name, str) or not name.strip():
            return jsonify({"error": "Name cannot be empty"}), 400

        user.name = name.strip()

    if "email" in data:
        email = data["email"]

        if not isinstance(email, str) or not email.strip():
            return jsonify({"error": "Valid email is required"}), 400

        email = email.strip().lower()

        existing_user = User.query.filter(
            User.email == email,
            User.id != user.id
        ).first()

        if existing_user:
            return jsonify({"error": "Email already registered"}), 409

        user.email = email

    # Update personal details
    for field in ["phone", "gender", "address", "emergency_contact"]:
        if field in data:
            value = data[field]

            if value is not None and not isinstance(value, str):
                return jsonify({"error": f"Invalid {field}"}), 400

            setattr(
                user,
                field,
                value.strip() if value and value.strip() else None
            )

    if "date_of_birth" in data:
        dob = data["date_of_birth"]

        if dob:
            try:
                user.date_of_birth = date.fromisoformat(dob)
            except (ValueError, TypeError):
                return jsonify({
                    "error": "Date of birth must be in YYYY-MM-DD format"
                }), 400
        else:
            user.date_of_birth = None

    # Password update
    current_password = data.get("current_password")
    new_password = data.get("new_password")

    if current_password is not None or new_password is not None:

        if not isinstance(current_password, str) or not current_password:
            return jsonify({
                "error": "Current password is required"
            }), 400

        if not isinstance(new_password, str) or len(new_password) < 8:
            return jsonify({
                "error": "New password must be at least 8 characters"
            }), 400

        if not user.check_password(current_password):
            return jsonify({
                "error": "Current password is incorrect"
            }), 400

        user.set_password(new_password)

    try:
        db.session.commit()
    except Exception:
        db.session.rollback()
        return jsonify({
            "error": "Profile could not be updated"
        }), 500

    return jsonify({
        "message": "Profile updated successfully",
        "user": {
            "id": user.id,
            "name": user.name,
            "email": user.email,
            "phone": user.phone,
            "date_of_birth": (
                user.date_of_birth.isoformat()
                if user.date_of_birth else None
            ),
            "gender": user.gender,
            "address": user.address,
            "emergency_contact": user.emergency_contact,
            "role": user.role
        }
    }), 200


# ---------------- CSV BOOKING EXPORT (M7) ----------------

@api_bp.route("/trekker/bookings/export", methods=["POST"])
@role_required("Trekker")
def request_booking_export():

    user = db.session.get(User, session["user_id"])

    if not user:
        return jsonify({"error": "User not found"}), 404

    try:
        from tasks import export_booking_history

        task = export_booking_history.delay(
            user.id,
            user.email
        )

        return jsonify({
            "message": (
                "Your CSV export has been queued. "
                "You will receive it by email when ready."
            ),
            "task_id": task.id
        }), 202

    except Exception as error:
        print(f"Export request failed: {error}")

        return jsonify({
            "error": "Unable to start booking history export"
        }), 500
