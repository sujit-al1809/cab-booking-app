from flask import Blueprint, jsonify
from flask_security import auth_required, current_user

from models import Driver, Ride
from utils import require_roles

drivers_bp = Blueprint("drivers", __name__, url_prefix="/api/drivers")


@drivers_bp.get("/available")
@auth_required("token")
def available_drivers():
    drivers = Driver.query.filter_by(is_available=True).order_by(Driver.rating.desc()).all()
    return jsonify({"drivers": [driver.to_dict() for driver in drivers]})


@drivers_bp.get("/dashboard")
@auth_required("token")
@require_roles("Driver", "Admin")
def dashboard():
    if current_user.role == "Driver" and current_user.driver_profile:
        driver_id = current_user.driver_profile.id
        rides = Ride.query.filter_by(driver_id=driver_id).order_by(Ride.created_at.desc()).all()
        earnings = round(sum(ride.fare for ride in rides if ride.status in {"Completed", "Paid"}), 2)
        return jsonify({"driver": current_user.driver_profile.to_dict(), "rides": [ride.to_dict() for ride in rides], "earnings": earnings})

    all_drivers = Driver.query.order_by(Driver.id.asc()).all()
    return jsonify({"drivers": [driver.to_dict() for driver in all_drivers]})
