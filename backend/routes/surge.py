from flask import Blueprint, jsonify, request

from services.surge import predict_surge

surge_bp = Blueprint("surge", __name__, url_prefix="/api")


@surge_bp.post("/predict-surge")
def predict_surge_route():
    payload = request.get_json(silent=True) or {}
    required = ["hour", "day_of_week", "active_rides", "available_drivers"]
    if not all(field in payload for field in required):
        return jsonify({"error": "hour, day_of_week, active_rides, and available_drivers are required"}), 400

    prediction = predict_surge(
        int(payload["hour"]),
        int(payload["day_of_week"]),
        int(payload["active_rides"]),
        int(payload["available_drivers"]),
    )
    return jsonify(prediction)
