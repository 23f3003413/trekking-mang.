from flask import Blueprint, jsonify, request
from decorators import role_required
from extensions import db
from models import User , StaffProfile , Trek , Booking
from datetime import date
from cache_service import invalidate_trek_cache

admin_bp = Blueprint("admin", __name__)

#admin dashboard statisics
@admin_bp.route("/dashboard", methods=["GET"])
@role_required("Admin")
def admin_dashboard():
    total_users = User.query.filter_by(role="Trekker").count()
    
    total_staff = User.query.filter_by(role="Trek Staff").count()
    
    total_treks = Trek.query.count()
    
    total_bookings = Booking.query.count()
    
    return jsonify({
        "total_users": total_users,
        "total_staff": total_staff,
        "total_treks": total_treks,
        "total_bookings": total_bookings
    }), 200

#view all users
@admin_bp.route("/users", methods=["GET"])
@role_required("Admin")
def get_users():
    users = User.query.order_by(User.id).all()
    
    return jsonify([
        {
            "id": user.id,
            "name": user.name,
            "email": user.email,
            "role": user.role,
            "is_active": user.is_active
        }
        for user in users
 
    ]), 200
    
    
#create  a trek staff profile
@admin_bp.route("/staff", methods=["POST"])
@role_required("Admin")
def create_staff():    
    data =  request.get_json(silent=True) or {}
    
    name = data.get("name")
    email = data.get("email")
    password = data.get("password")
    
    if not all(
        isinstance(value , str) and value.strip() for value in [name, email, password]
    ):
        return jsonify({"error": "Name, email, and password are required"}), 400
    
    name = name.strip()
    email = email.strip().lower()
    if "@" not in email:
        return jsonify({"error": "Invalid email address"}), 400
    password = password.strip()
    
    if len(password) < 8:
        return jsonify({"error": "Password must be at least 8 characters long"}), 400
    
    if User.query.filter_by(email=email).first():
        return jsonify({"error": "Email already registered"}), 409
    
    staff_user = User(name=name, email=email, role="Trek Staff", is_active=True)
    staff_user.set_password(password)
    
    db.session.add(staff_user)
    db.session.flush()  # Flush to get the staff_user.id before committing
    
    profile = StaffProfile(user_id=staff_user.id)
    db.session.add(profile)
    db.session.commit()
    
    return jsonify({
        "message": "Trek Staff profile created successfully",
        "staff": {
            "id": staff_user.id,
            "name": staff_user.name,
            "email": staff_user.email,
            "role": staff_user.role
        }
    }), 201
    
@admin_bp.route("/users/<int:user_id>/status", methods=["PATCH"])    
@role_required("Admin")
def update_user_status(user_id):
    data = request.get_json(silent=True) or {}
    is_active = data.get("is_active")
    
    if not isinstance(is_active, bool):
        return jsonify({"error": "is_active must be true or false"}), 400
    user = db.session.get(User, user_id)
    
    if not user:
        return jsonify({"error": "User not found"}), 404
    
    if user.role == "Admin" and not is_active:
        return jsonify({"error": "Admin accounts cannot be deactivated through this endpoint"}), 400
    
    user.is_active = is_active
    db.session.commit()

    return jsonify({
        "message": "User status updated successfully",
        "user": {
            "id": user.id,
            "name": user.name,
            "is_active": user.is_active
        }
    }), 200
    
    # ---------------- TREK MANAGEMENT ----------------

VALID_DIFFICULTIES = ["Easy", "Moderate", "Hard"]
VALID_TREK_STATUSES = [
    "Pending", "Approved", "Open", "Closed", "Completed"
]


def validate_staff(staff_id):
    """Check whether the assigned staff member is active Trek Staff."""
    if staff_id is None:
        return None

    if isinstance(staff_id, bool) or not isinstance(staff_id, int):
        return "assigned_staff_id must be an integer"

    staff = User.query.filter_by(
        id=staff_id,
        role="Trek Staff",
        is_active=True
    ).first()

    if not staff:
        return "Assigned staff must be an active Trek Staff member"

    return None


def serialize_trek(trek):
    return {
        "id": trek.id,
        "name": trek.name,
        "location": trek.location,
        "difficulty": trek.difficulty,
        "duration": trek.duration,
        "available_slots": trek.available_slots,
        "assigned_staff_id": trek.assigned_staff_id,
        "assigned_staff_name": (
            trek.assigned_staff.name if trek.assigned_staff else None
        ),
        "status": trek.status,
        "start_date": trek.start_date.isoformat(),
        "end_date": trek.end_date.isoformat()
    }


# 1. CREATE TREK
@admin_bp.route("/treks", methods=["POST"])
@role_required("Admin")
def create_trek():
    data = request.get_json(silent=True) or {}

    required_fields = [
        "name", "location", "difficulty",
        "duration", "available_slots",
        "start_date", "end_date"
    ]

    if not all(field in data for field in required_fields):
        return jsonify({"error": "All required trek fields must be provided"}), 400

    name = data["name"]
    location = data["location"]
    difficulty = data["difficulty"]

    if not all(
        isinstance(value, str) and value.strip()
        for value in [name, location, difficulty]
    ):
        return jsonify({"error": "Invalid name, location or difficulty"}), 400

    duration = data["duration"]
    slots = data["available_slots"]

    if (
        isinstance(duration, bool) or not isinstance(duration, int)
        or duration <= 0
    ):
        return jsonify({"error": "Duration must be a positive integer"}), 400

    if (
        isinstance(slots, bool) or not isinstance(slots, int)
        or slots < 0
    ):
        return jsonify({"error": "Available slots must be a non-negative integer"}), 400

    if difficulty not in VALID_DIFFICULTIES:
        return jsonify({"error": "Invalid difficulty"}), 400

    try:
        start_date = date.fromisoformat(data["start_date"])
        end_date = date.fromisoformat(data["end_date"])
    except (ValueError, TypeError):
        return jsonify({"error": "Dates must use YYYY-MM-DD format"}), 400

    if end_date < start_date:
        return jsonify({"error": "End date cannot be before start date"}), 400

    status = data.get("status", "Pending")
    staff_id = data.get("assigned_staff_id")

    if status not in VALID_TREK_STATUSES:
        return jsonify({"error": "Invalid trek status"}), 400

    staff_error = validate_staff(staff_id)
    if staff_error:
        return jsonify({"error": staff_error}), 400

    if status == "Open" and staff_id is None:
        return jsonify({
            "error": "A trek must have assigned active staff before opening"
        }), 400

    trek = Trek(
        name=name.strip(),
        location=location.strip(),
        difficulty=difficulty,
        duration=duration,
        available_slots=slots,
        assigned_staff_id=staff_id,
        status=status,
        start_date=start_date,
        end_date=end_date
    )

    try:
        db.session.add(trek)
        db.session.commit()
        invalidate_trek_cache()
    except Exception:
        db.session.rollback()
        return jsonify({"error": "Could not create trek"}), 500

    return jsonify({
        "message": "Trek created successfully",
        "trek": serialize_trek(trek)
    }), 201


# 2. VIEW ALL TREKS
@admin_bp.route("/treks", methods=["GET"])
@role_required("Admin")
def get_treks():
    treks = Trek.query.order_by(Trek.id).all()

    return jsonify([
        serialize_trek(trek) for trek in treks
    ]), 200


# 3. UPDATE TREK
@admin_bp.route("/treks/<int:trek_id>", methods=["PUT"])
@role_required("Admin")
def update_trek(trek_id):
    trek = db.session.get(Trek, trek_id)

    if not trek:
        return jsonify({"error": "Trek not found"}), 404

    data = request.get_json(silent=True)

    if not isinstance(data, dict) or not data:
        return jsonify({"error": "Update data is required"}), 400

    allowed_fields = {
        "name", "location", "difficulty", "duration",
        "available_slots", "assigned_staff_id",
        "status", "start_date", "end_date"
    }

    if not set(data).issubset(allowed_fields):
        return jsonify({"error": "Unknown or unsupported field"}), 400

    updated = {
        "name": data.get("name", trek.name),
        "location": data.get("location", trek.location),
        "difficulty": data.get("difficulty", trek.difficulty),
        "duration": data.get("duration", trek.duration),
        "available_slots": data.get("available_slots", trek.available_slots),
        "assigned_staff_id": data.get("assigned_staff_id", trek.assigned_staff_id),
        "status": data.get("status", trek.status),
        "start_date": trek.start_date,
        "end_date": trek.end_date
    }

    if "start_date" in data:
        try:
            updated["start_date"] = date.fromisoformat(data["start_date"])
        except (ValueError, TypeError):
            return jsonify({"error": "Invalid start date"}), 400

    if "end_date" in data:
        try:
            updated["end_date"] = date.fromisoformat(data["end_date"])
        except (ValueError, TypeError):
            return jsonify({"error": "Invalid end date"}), 400

    if not all(
        isinstance(updated[field], str) and updated[field].strip()
        for field in ["name", "location"]
    ):
        return jsonify({"error": "Name and location must be non-empty strings"}), 400

    if updated["difficulty"] not in VALID_DIFFICULTIES:
        return jsonify({"error": "Invalid difficulty"}), 400

    if (
        isinstance(updated["duration"], bool)
        or not isinstance(updated["duration"], int)
        or updated["duration"] <= 0
    ):
        return jsonify({"error": "Duration must be a positive integer"}), 400

    if (
        isinstance(updated["available_slots"], bool)
        or not isinstance(updated["available_slots"], int)
        or updated["available_slots"] < 0
    ):
        return jsonify({"error": "Available slots must be non-negative"}), 400

    if updated["status"] not in VALID_TREK_STATUSES:
        return jsonify({"error": "Invalid trek status"}), 400

    if updated["end_date"] < updated["start_date"]:
        return jsonify({"error": "End date cannot be before start date"}), 400

    staff_error = validate_staff(updated["assigned_staff_id"])
    if staff_error:
        return jsonify({"error": staff_error}), 400

    if updated["status"] == "Open" and updated["assigned_staff_id"] is None:
        return jsonify({
            "error": "A trek must have assigned active staff before opening"
        }), 400

    for field in allowed_fields:
        if field in data:
            value = updated[field]
            if field in ["name", "location"]:
                value = value.strip()
            setattr(trek, field, value)

    try:
        db.session.commit()
        invalidate_trek_cache()
    except Exception:
        db.session.rollback()
        return jsonify({"error": "Could not update trek"}), 500

    return jsonify({
        "message": "Trek updated successfully",
        "trek": serialize_trek(trek)
    }), 200


# 4. DELETE TREK
@admin_bp.route("/treks/<int:trek_id>", methods=["DELETE"])
@role_required("Admin")
def delete_trek(trek_id):
    trek = db.session.get(Trek, trek_id)

    if not trek:
        return jsonify({"error": "Trek not found"}), 404

    # Preserve booking history
    if Booking.query.filter_by(trek_id=trek_id).first():
        return jsonify({
            "error": "Cannot delete a trek with booking records. Close it instead."
        }), 409

    try:
        db.session.delete(trek)
        db.session.commit()
        invalidate_trek_cache() 
    except Exception:
        db.session.rollback()
        return jsonify({"error": "Could not delete trek"}), 500

    return jsonify({"message": "Trek deleted successfully"}), 200

# 5. SEARCH TREKS BY NAME OR ID
@admin_bp.route("/search/treks", methods=["GET"])
@role_required("Admin")
def search_treks():
    query = request.args.get("q", "").strip()

    if not query:
        return jsonify({"error": "Search query is required"}), 400

    treks = Trek.query

    # Search by numeric ID or trek name
    if query.isdigit():
        treks = treks.filter(
            (Trek.id == int(query)) |
            (Trek.name.ilike(f"%{query}%"))
        )
    else:
        treks = treks.filter(Trek.name.ilike(f"%{query}%"))

    results = treks.order_by(Trek.id).all()

    return jsonify([
        serialize_trek(trek) for trek in results
    ]), 200
    
# 6. SEARCH TREK STAFF BY NAME OR ID
@admin_bp.route("/search/staff", methods=["GET"])
@role_required("Admin")
def search_staff():
    query = request.args.get("q", "").strip()

    if not query:
        return jsonify({"error": "Search query is required"}), 400

    staff = User.query.filter_by(role="Trek Staff")

    if query.isdigit():
        staff = staff.filter(
            (User.id == int(query)) |
            (User.name.ilike(f"%{query}%"))
        )
    else:
        staff = staff.filter(User.name.ilike(f"%{query}%"))

    results = staff.order_by(User.id).all()

    return jsonify([
        {
            "id": member.id,
            "name": member.name,
            "email": member.email,
            "is_active": member.is_active
        }
        for member in results
    ]), 200    
    
# 7. SEARCH USERS BY NAME OR ID
@admin_bp.route("/search/users", methods=["GET"])
@role_required("Admin")
def search_users():
    query = request.args.get("q", "").strip()

    if not query:
        return jsonify({"error": "Search query is required"}), 400

    users = User.query.filter_by(role="Trekker")

    if query.isdigit():
        users = users.filter(
            (User.id == int(query)) |
            (User.name.ilike(f"%{query}%"))
        )
    else:
        users = users.filter(User.name.ilike(f"%{query}%"))

    results = users.order_by(User.id).all()

    return jsonify([
        {
            "id": user.id,
            "name": user.name,
            "email": user.email,
            "is_active": user.is_active
        }
        for user in results
    ]), 200    
    
# 8. VIEW ALL TREK STAFF
@admin_bp.route("/staff", methods=["GET"])
@role_required("Admin")
def get_staff():
    staff_members = User.query.filter_by(
        role="Trek Staff"
    ).order_by(User.id).all()

    return jsonify([
        {
            "id": staff.id,
            "name": staff.name,
            "email": staff.email,
            "is_active": staff.is_active,
            "phone": staff.staff_profile.phone if staff.staff_profile else None,
            "experience_years": (
                staff.staff_profile.experience_years
                if staff.staff_profile else 0
            ),
            "specialization": (
                staff.staff_profile.specialization
                if staff.staff_profile else None
            )
        }
        for staff in staff_members
    ]), 200    
    
# 9. UPDATE TREK STAFF PROFILE
@admin_bp.route("/staff/<int:staff_id>", methods=["PUT"])
@role_required("Admin")
def update_staff(staff_id):
    staff = User.query.filter_by(
        id=staff_id,
        role="Trek Staff"
    ).first()

    if not staff:
        return jsonify({"error": "Trek Staff not found"}), 404

    data = request.get_json(silent=True)

    if not isinstance(data, dict) or not data:
        return jsonify({"error": "Update data is required"}), 400

    allowed_fields = {
        "phone",
        "experience_years",
        "specialization"
    }

    if not set(data).issubset(allowed_fields):
        return jsonify({"error": "Invalid or unsupported field"}), 400

    profile = staff.staff_profile

    if not profile:
        profile = StaffProfile(user_id=staff.id)
        db.session.add(profile)

    if "phone" in data:
        phone = data["phone"]

        if phone is not None and (
            not isinstance(phone, str) or not phone.strip()
        ):
            return jsonify({"error": "Invalid phone number"}), 400

        profile.phone = phone.strip() if phone else None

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

    if "specialization" in data:
        specialization = data["specialization"]

        if specialization is not None and (
            not isinstance(specialization, str)
            or not specialization.strip()
        ):
            return jsonify({"error": "Invalid specialization"}), 400

        profile.specialization = (
            specialization.strip() if specialization else None
        )

    try:
        db.session.commit()
    except Exception:
        db.session.rollback()
        return jsonify({"error": "Could not update staff profile"}), 500

    return jsonify({
        "message": "Staff profile updated successfully",
        "staff": {
            "id": staff.id,
            "name": staff.name,
            "email": staff.email,
            "phone": profile.phone,
            "experience_years": profile.experience_years,
            "specialization": profile.specialization
        }
    }), 200
    
@admin_bp.route("/bookings", methods=["GET"])
@role_required("Admin")
def get_all_bookings():
    bookings = Booking.query.order_by(
        Booking.booking_date.desc()
    ).all()

    return jsonify([
        {
            "id": booking.id,
            "user_id": booking.user_id,
            "trekker_name": booking.user.name,
            "trek_id": booking.trek_id,
            "trek_name": booking.trek.name,
            "booking_status": booking.booking_status,
            "payment_status": booking.payment_status,
            "booking_date": booking.booking_date.isoformat()
            if booking.booking_date else None
        }
        for booking in bookings
    ]), 200    

@admin_bp.route("/statistics", methods=["GET"])
@role_required("Admin")
def get_trekking_statistics():
    total_treks = Trek.query.count()
    total_users = User.query.filter_by(role="Trekker").count()
    total_staff = User.query.filter_by(role="Trek Staff").count()
    total_bookings = Booking.query.count()

    booking_status_counts = {
        "Booked": Booking.query.filter_by(
            booking_status="Booked"
        ).count(),
        "Cancelled": Booking.query.filter_by(
            booking_status="Cancelled"
        ).count(),
        "Completed": Booking.query.filter_by(
            booking_status="Completed"
        ).count()
    }

    trek_status_counts = {
        "Pending": Trek.query.filter_by(status="Pending").count(),
        "Approved": Trek.query.filter_by(status="Approved").count(),
        "Open": Trek.query.filter_by(status="Open").count(),
        "Closed": Trek.query.filter_by(status="Closed").count(),
        "Completed": Trek.query.filter_by(status="Completed").count()
    }

    return jsonify({
        "total_treks": total_treks,
        "total_users": total_users,
        "total_staff": total_staff,
        "total_bookings": total_bookings,
        "booking_status": booking_status_counts,
        "trek_status": trek_status_counts
    }), 200
            