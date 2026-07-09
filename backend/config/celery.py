import os

from celery import Celery
from celery.schedules import crontab

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")

app = Celery("config")
app.config_from_object("django.conf:settings", namespace="CELERY")
app.autodiscover_tasks()

app.conf.beat_schedule = {
    "weekly-insight-synthesis": {
        "task": "analysis.tasks.generate_weekly_insights_for_all_users",
        "schedule": crontab(day_of_week="monday", hour=6, minute=0),
    },
    "daily-reminder-notifications": {
        "task": "notifications.tasks.send_reminder_notifications",
        "schedule": crontab(minute=7),
    },
}
