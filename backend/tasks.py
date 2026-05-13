import logging
from datetime import datetime, timedelta

from celery.schedules import crontab
from flask import current_app
from flask_mail import Message

from extensions import celery, mail
from models import Driver, Ride

logger = logging.getLogger(__name__)


def init_celery(app):
    celery.conf.update(app.config)
    celery.conf.beat_schedule = {
        "weekly-driver-payout-report": {
            "task": "generate_driver_payout_report",
            "schedule": crontab(minute=0, hour=8, day_of_week="mon"),
        }
    }

    class ContextTask(celery.Task):
        def __call__(self, *args, **kwargs):
            with app.app_context():
                return self.run(*args, **kwargs)

    celery.Task = ContextTask
    return celery


@celery.task(name="generate_driver_payout_report")
def generate_driver_payout_report():
    week_start = datetime.utcnow() - timedelta(days=7)
    drivers = Driver.query.all()
    reports = []

    for driver in drivers:
        rides = Ride.query.filter(
            Ride.driver_id == driver.id,
            Ride.created_at >= week_start,
            Ride.status.in_(["Completed", "Paid"]),
        ).all()
        total_earnings = round(sum(ride.fare for ride in rides), 2)
        reports.append({"driver_id": driver.id, "name": driver.name, "earnings": total_earnings})

        recipient = driver.user.email if driver.user else None
        if recipient:
            body = (
                f"Hello {driver.name},\n\n"
                f"Your weekly payout summary is ready.\n"
                f"Completed rides: {len(rides)}\n"
                f"Total earnings: ${total_earnings:.2f}\n"
            )
            try:
                if current_app.config.get("MAIL_SUPPRESS_SEND", True):
                    logger.info("Suppressed payout email for %s", recipient)
                else:
                    mail.send(Message(subject="Weekly Driver Payout Report", recipients=[recipient], body=body))
            except Exception as exc:
                logger.exception("Failed to send payout email to %s", recipient)

    return {"generated": len(reports), "reports": reports}
