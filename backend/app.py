from flask import Flask, jsonify
from flask_cors import CORS
from flask_security import Security
from flask_security.datastore import SQLAlchemyUserDatastore

from config import Config
from extensions import db, mail
from models import Driver, Payment, Ride, Role, User
from routes import auth_bp, drivers_bp, rides_bp, surge_bp
from tasks import init_celery

security = Security()
celery = None


def ensure_roles():
    roles = {
        "Rider": "Cab rider",
        "Driver": "Driver partner",
        "Admin": "System administrator",
    }
    for name, description in roles.items():
        if not Role.query.filter_by(name=name).first():
            db.session.add(Role(name=name, description=description))
    db.session.commit()


def create_app():
    global celery

    app = Flask(__name__)
    app.config.from_object(Config)

    CORS(app, supports_credentials=True)
    db.init_app(app)
    mail.init_app(app)

    user_datastore = SQLAlchemyUserDatastore(db, User, Role)
    security.init_app(app, user_datastore)
    celery = init_celery(app)

    app.register_blueprint(auth_bp)
    app.register_blueprint(drivers_bp)
    app.register_blueprint(rides_bp)
    app.register_blueprint(surge_bp)

    @app.get("/")
    def health_check():
        return jsonify({"message": "Cab Booking API is running"})

    @app.after_request
    def add_headers(response):
        response.headers["Cache-Control"] = "no-store"
        return response

    with app.app_context():
        db.create_all()
        ensure_roles()

    return app


app = create_app()


if __name__ == "__main__":
    app.run(debug=True)
