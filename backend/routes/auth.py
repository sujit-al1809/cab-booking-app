from flask import Blueprint, jsonify, request
from flask_security import hash_password
from flask_security.utils import verify_password

from extensions import db
from models import Driver, Role, User
from utils import normalize_role, serialize_user

auth_bp = Blueprint("auth", __name__, url_prefix="/api/auth")


@auth_bp.post("/register")
def register():
    payload = request.get_json(silent=True) or {}
    email = (payload.get("email") or "").strip().lower()
    password = payload.get("password") or ""
    role_name = normalize_role(payload.get("role") or "Rider")

    if not email or not password:
        return jsonify({"error": "Email and password are required"}), 400

    if User.query.filter_by(email=email).first():
        return jsonify({"error": "User already exists"}), 409

    role = Role.query.filter_by(name=role_name).first()
    if not role:
        return jsonify({"error": f"Role '{role_name}' is not available"}), 400

    user = User(email=email, password=hash_password(password), role=role_name)
    user.roles.append(role)
    db.session.add(user)
    db.session.flush()

    if role_name == "Driver":
        driver = Driver(
            user_id=user.id,
            name=payload.get("name") or email.split("@")[0],
            vehicle_type=payload.get("vehicle_type") or "Car",
            is_available=True,
            rating=float(payload.get("rating") or 5.0),
        )
        db.session.add(driver)

    db.session.commit()
    return jsonify({"message": "Registered successfully", "user": serialize_user(user)}), 201


@auth_bp.post("/login")
def login():
    payload = request.get_json(silent=True) or {}
    email = (payload.get("email") or "").strip().lower()
    password = payload.get("password") or ""

    user = User.query.filter_by(email=email).first()
    if not user or not verify_password(password, user.password):
        return jsonify({"error": "Invalid email or password"}), 401

    return jsonify({"token": user.get_auth_token(), "user": serialize_user(user)})
