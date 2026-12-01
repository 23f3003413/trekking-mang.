
import os
from celery import Celery
from celery.schedules import crontab


def make_celery(app):
    celery = Celery(
        app.import_name,
        include=["tasks"],
        broker=os.environ.get(
            "CELERY_BROKER_URL",
            "redis://localhost:6379/0"
        ),
        backend=os.environ.get(
            "CELERY_RESULT_BACKEND",
            "redis://localhost:6379/0"
        )
    )

    celery.conf.update(
        timezone="Asia/Kolkata",
        enable_utc=True,
        beat_schedule={
            "daily-trek-reminders": {
                "task": "tasks.send_trek_reminders",
                "schedule": crontab(hour=8, minute=0),
            },
            "monthly-trek-report": {
                "task": "tasks.generate_monthly_report",
                "schedule": crontab(day_of_month=1, hour=9, minute=0),
            },
        }
    )

    class ContextTask(celery.Task):
        def __call__(self, *args, **kwargs):
            with app.app_context():
                return self.run(*args, **kwargs)

    celery.Task = ContextTask

    return celery
