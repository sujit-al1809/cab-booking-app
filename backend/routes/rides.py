from flask import Blueprint, jsonify, request
from flask_security import auth_required, current_user

from extensions import db
from models import Driver, Payment, Ride
from utils import require_roles

rides_bp = Blueprint("rides", __name__, url_prefix="/api/rides")


def estimate_base_fare(distance_km: float, surge_multiplier: float = 1.0) -> float:
    return round(max(40.0, 25.0 + (distance_km * 12.0)) * surge_multiplier, 2)


@rides_bp.post("/estimate-fare")
@auth_required("token")
def estimate_fare():
    payload = request.get_json(silent=True) or {}
    distance_km = float(payload.get("distance_km") or 0)
    surge_multiplier = float(payload.get("surge_multiplier") or 1.0)
    fare = estimate_base_fare(distance_km, surge_multiplier)
    return jsonify({"distance_km": distance_km, "surge_multiplier": surge_multiplier, "fare": fare})


@rides_bp.post("/book")
@auth_required("token")
@require_roles("Rider", "Admin")
def book_ride():
    payload = request.get_json(silent=True) or {}
    required = ["pickup", "dropoff", "distance_km"]
    if not all(payload.get(field) for field in required):
        return jsonify({"error": "pickup, dropoff, and distance_km are required"}), 400

    distance_km = float(payload.get("distance_km"))
    surge_multiplier = float(payload.get("surge_multiplier") or 1.0)
    fare = estimate_base_fare(distance_km, surge_multiplier)
    driver = Driver.query.filter_by(is_available=True).order_by(Driver.rating.desc()).first()

    ride = Ride(
        rider_id=current_user.id,
        driver_id=driver.id if driver else None,
        pickup=payload.get("pickup"),
        dropoff=payload.get("dropoff"),
        distance_km=distance_km,
        fare=fare,
        status="Booked",
    )
    db.session.add(ride)
    db.session.flush()

    payment = Payment(
        ride_id=ride.id,
        amount=fare,
        method=payload.get("method") or "Cash",
        status="Pending",
    )
    db.session.add(payment)

    if driver:
        driver.is_available = False

    db.session.commit()
    return jsonify({"message": "Ride booked", "ride": ride.to_dict()}), 201


@rides_bp.get("/<int:ride_id>")
@auth_required("token")
def get_ride(ride_id):
    ride = Ride.query.get_or_404(ride_id)
    if current_user.role not in {"Admin"} and ride.rider_id != current_user.id and ride.driver_id != getattr(current_user.driver_profile, "id", None):
        return jsonify({"error": "Unauthorized"}), 403
    return jsonify({"ride": ride.to_dict()})


@rides_bp.put("/<int:ride_id>/status")
@auth_required("token")
@require_roles("Driver", "Admin")
def update_ride_status(ride_id):
    ride = Ride.query.get_or_404(ride_id)
    if current_user.role == "Driver":
        driver_profile = current_user.driver_profile
        if not driver_profile or ride.driver_id != driver_profile.id:
            return jsonify({"error": "Drivers can only update their assigned rides"}), 403

    payload = request.get_json(silent=True) or {}
    status = (payload.get("status") or "").strip()
    if not status:
        return jsonify({"error": "status is required"}), 400

    ride.status = status
    if status in {"Completed", "Cancelled"} and ride.driver:
        ride.driver.is_available = True
    db.session.commit()
    return jsonify({"message": "Ride status updated", "ride": ride.to_dict()})


@rides_bp.get("/history")
@auth_required("token")
def ride_history():
    if current_user.role == "Rider":
        rides = Ride.query.filter_by(rider_id=current_user.id).order_by(Ride.created_at.desc()).all()
    elif current_user.role == "Driver" and current_user.driver_profile:
        rides = Ride.query.filter_by(driver_id=current_user.driver_profile.id).order_by(Ride.created_at.desc()).all()
    else:
        rides = Ride.query.order_by(Ride.created_at.desc()).all()
    return jsonify({"rides": [ride.to_dict() for ride in rides]})
