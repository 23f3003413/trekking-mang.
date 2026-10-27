from flask import Blueprint, jsonify, request
from decorators import role_required
from extensions import db
from models import User , StaffProfile

admin_bp = Blueprint("admin", __name__)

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
            "id": staff.id,
            "name": staff.name,
            "email": staff.email,
            "role": staff.role
        }
    }), 201
    
@admin_bp.route("/users/<int:user_id>/status", methods=["PATCH"])    
@role_required("Admin")
def update_user_status(user_id):
    data = request.get_json(silent=True) or {}
    is_active = data.get("is_active")
    
    if not isinstance(is_active, bool):
        return jsonify({"error": "is_active must be true or false"}), 400
    user = User.query.get(user_id)
    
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