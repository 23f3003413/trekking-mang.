
from functools import wraps

from flask import jsonify, session
from models import User


def role_required(*allowed_roles):
    def decorator(view_function):
        @wraps(view_function)
        def wrapper(*args, **kwargs):
            user_id = session.get("user_id")

            if not user_id:
                return jsonify({"error": "Login required"}), 401

            user = User.query.get(user_id)

            if not user or not user.is_active:
                session.clear()
                return jsonify({"error": "Invalid or inactive account"}), 401

            if user.role not in allowed_roles:
                return jsonify({"error": "Access forbidden"}), 403

            return view_function(*args, **kwargs)

        return wrapper
    return decorator
