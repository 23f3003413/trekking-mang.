
from flask import Blueprint, request, jsonify, session
from models import User, db
from datetime import date

auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/register", methods=["POST"])
def register():
    data = request.get_json(silent=True) or {}

    if not isinstance(data, dict):
        return jsonify({"error": "Invalid registration data"}), 400

    name = data.get("name")
    email = data.get("email")
    password = data.get("password")

    if not all(isinstance(value, str) for value in (name, email, password)):
        return jsonify({
            "error": "Name, email and password are required"
        }), 400

    name = name.strip()
    email = email.strip().lower()

    if not name or not email or not password:
        return jsonify({
            "error": "Name, email and password are required"
        }), 400

    if len(password) < 8:
        return jsonify({
            "error": "Password must be at least 8 characters"
        }), 400

    if User.query.filter_by(email=email).first():
        return jsonify({"error": "Email already registered"}), 409

    phone = data.get("phone")
    gender = data.get("gender")
    address = data.get("address")
    emergency_contact = data.get("emergency_contact")
    dob = data.get("date_of_birth")

    for field, value in {
        "phone": phone,
        "gender": gender,
        "address": address,
        "emergency_contact": emergency_contact
    }.items():
        if value is not None and not isinstance(value, str):
            return jsonify({"error": f"Invalid {field}"}), 400

    if gender and gender not in [
        "Male", "Female", "Other", "Prefer not to say"
    ]:
        return jsonify({"error": "Invalid gender"}), 400

    date_of_birth = None
    if dob:
        try:
            date_of_birth = date.fromisoformat(dob)
            if date_of_birth >= date.today():
                return jsonify({
                    "error": "Date of birth must be in the past"
                }), 400
        except (ValueError, TypeError):
            return jsonify({
                "error": "Date of birth must use YYYY-MM-DD format"
            }), 400

    user = User(
        name=name,
        email=email,
        role="Trekker",
        phone=phone.strip() if phone else None,
        date_of_birth=date_of_birth,
        gender=gender,
        address=address.strip() if address else None,
        emergency_contact=(
            emergency_contact.strip() if emergency_contact else None
        )
    )

    user.set_password(password)

    try:
        db.session.add(user)
        db.session.commit()
    except Exception:
        db.session.rollback()
        return jsonify({"error": "Registration failed"}), 500

    return jsonify({
        "message": "Registration successful"
    }), 201


@auth_bp.route("/login", methods=["POST"])
def login():
    data = request.get_json(silent=True) or {}

    email = data.get("email")
    password = data.get("password")

    if not isinstance(email, str) or not isinstance(password, str):
        return jsonify({
            "error": "Email and password are required"
        }), 400

    email = email.strip().lower()

    if not email or not password:
        return jsonify({
            "error": "Email and password are required"
        }), 400

    user = User.query.filter_by(email=email).first()

    if not user or not user.check_password(password):
        return jsonify({"error": "Invalid email or password"}), 401

    if not user.is_active:
        return jsonify({"error": "Account is inactive"}), 403

    session.clear()
    session["user_id"] = user.id
    session["role"] = user.role

    return jsonify({
        "message": "Login successful",
        "user": {
            "id": user.id,
            "name": user.name,
            "email": user.email,
            "role": user.role
        }
    }), 200


@auth_bp.route("/logout", methods=["POST"])
def logout():
    session.clear()
    return jsonify({"message": "Logout successful"}), 200
