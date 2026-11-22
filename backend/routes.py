
from flask import Blueprint, jsonify, request, session
from decorators import role_required
from models import Trek, Booking
from extensions import db

api_bp = Blueprint("api", __name__)


# Get only treks assigned to the logged-in staff member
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

    if not isinstance(slots, int) or isinstance(slots, bool) or slots < 0:
        return jsonify({"error": "Available slots must be a non-negative integer"}), 400

    trek.available_slots = slots
    db.session.commit()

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
        return jsonify({"error": "Status must be Open or Closed"}), 400

    trek.status = status
    db.session.commit()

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

    trek.progress = progress
    db.session.commit()

    return jsonify({
        "message": "Trek progress updated successfully",
        "progress": trek.progress
    })


# Existing Trekker Dashboard
@api_bp.route("/trekker/dashboard", methods=["GET"])
@role_required("Trekker")
def trekker_dashboard():

    return jsonify({
        "message": "Welcome to the Trekker Dashboard"
    })
