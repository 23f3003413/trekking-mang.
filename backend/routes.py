from flask import Blueprint, jsonify
from decorators import role_required

api_bp = Blueprint("api", __name__)





@api_bp.route("/staff/dashboard", methods=["GET"])
@role_required("Trek Staff")
def staff_dashboard():
    return jsonify({"message": "Welcome to the Trek Staff Dashboard"})


@api_bp.route("/trekker/dashboard", methods=["GET"])
@role_required("Trekker")
def trekker_dashboard():
    return jsonify({"message": "Welcome to the Trekker Dashboard"})
