from datetime import datetime
from uuid import uuid4

from flask_security import RoleMixin, UserMixin

from extensions import db

roles_users = db.Table(
    "roles_users",
    db.Column("user_id", db.Integer, db.ForeignKey("user.id"), nullable=False),
    db.Column("role_id", db.Integer, db.ForeignKey("role.id"), nullable=False),
)


class Role(db.Model, RoleMixin):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(80), unique=True, nullable=False)
    description = db.Column(db.String(255))


class User(db.Model, UserMixin):
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(255), unique=True, nullable=False)
    password = db.Column(db.String(255), nullable=False)
    active = db.Column(db.Boolean, default=True)
    fs_uniquifier = db.Column(db.String(64), unique=True, nullable=False, default=lambda: str(uuid4()))
    role = db.Column(db.String(32), nullable=False, default="Rider")
    roles = db.relationship("Role", secondary=roles_users, backref=db.backref("users", lazy="dynamic"))
    driver_profile = db.relationship("Driver", back_populates="user", uselist=False)
    rides_as_rider = db.relationship("Ride", back_populates="rider", foreign_keys="Ride.rider_id")
    rides_as_driver = db.relationship("Ride", back_populates="driver", foreign_keys="Ride.driver_id")

    def to_dict(self):
        return {
            "id": self.id,
            "email": self.email,
            "role": self.role,
            "active": self.active,
        }


class Driver(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), unique=True, nullable=False)
    name = db.Column(db.String(120), nullable=False)
    vehicle_type = db.Column(db.String(80), nullable=False)
    is_available = db.Column(db.Boolean, default=True)
    rating = db.Column(db.Float, default=5.0)
    user = db.relationship("User", back_populates="driver_profile")
    rides = db.relationship("Ride", back_populates="driver", foreign_keys="Ride.driver_id")

    def to_dict(self):
        return {
            "id": self.id,
            "user_id": self.user_id,
            "name": self.name,
            "vehicle_type": self.vehicle_type,
            "is_available": self.is_available,
            "rating": self.rating,
            "email": self.user.email if self.user else None,
        }


class Ride(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    rider_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    driver_id = db.Column(db.Integer, db.ForeignKey("driver.id"), nullable=True)
    pickup = db.Column(db.String(255), nullable=False)
    dropoff = db.Column(db.String(255), nullable=False)
    distance_km = db.Column(db.Float, nullable=False)
    fare = db.Column(db.Float, nullable=False)
    status = db.Column(db.String(40), default="Requested", nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    rider = db.relationship("User", back_populates="rides_as_rider", foreign_keys=[rider_id])
    driver = db.relationship("Driver", back_populates="rides", foreign_keys=[driver_id])
    payment = db.relationship("Payment", back_populates="ride", uselist=False, cascade="all, delete-orphan")

    def to_dict(self):
        return {
            "id": self.id,
            "rider_id": self.rider_id,
            "driver_id": self.driver_id,
            "driver_name": self.driver.name if self.driver else None,
            "pickup": self.pickup,
            "dropoff": self.dropoff,
            "distance_km": self.distance_km,
            "fare": self.fare,
            "status": self.status,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "payment": self.payment.to_dict() if self.payment else None,
        }


class Payment(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    ride_id = db.Column(db.Integer, db.ForeignKey("ride.id"), unique=True, nullable=False)
    amount = db.Column(db.Float, nullable=False)
    method = db.Column(db.String(40), nullable=False)
    status = db.Column(db.String(40), default="Pending", nullable=False)
    ride = db.relationship("Ride", back_populates="payment")

    def to_dict(self):
        return {
            "id": self.id,
            "ride_id": self.ride_id,
            "amount": self.amount,
            "method": self.method,
            "status": self.status,
        }
