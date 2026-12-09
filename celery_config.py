
import os

from celery import Celery
from celery.schedules import crontab


CELERY_BROKER_URL = os.environ.get(
    "CELERY_BROKER_URL",
    "redis://localhost:6379/1"
)

CELERY_RESULT_BACKEND = os.environ.get(
    "CELERY_RESULT_BACKEND",
    "redis://localhost:6379/2"
)


celery_app = Celery(
    "gradex",
    broker=CELERY_BROKER_URL,
    backend=CELERY_RESULT_BACKEND,
    include=["tasks"]
)


celery_app.conf.update(

    task_serializer="json",

    result_serializer="json",

    accept_content=["json"],

    timezone="Asia/Kolkata",

    enable_utc=True,

    task_track_started=True,

    result_expires=3600,

    broker_connection_retry_on_startup=True,

    worker_prefetch_multiplier=1,

    beat_schedule={

    'daily-examination-reminders': {

        'task': 'gradex.send_daily_reminders',

        'schedule': crontab(
            hour=0,
            minute=5
        )

    },

    'monthly-activity-report': {

        'task': 'gradex.send_monthly_report',

        'schedule': crontab(
            day_of_month=1,
            hour=8,
            minute=0
        )

    }

}

)
