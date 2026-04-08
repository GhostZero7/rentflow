"""
Celery application configuration.
"""
import os
from celery import Celery
from celery.schedules import crontab

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')

app = Celery('rentflow')
app.config_from_object('django.conf:settings', namespace='CELERY')
app.autodiscover_tasks()


# ── Periodic Task Schedule ─────────────────────────────────────────────────
app.conf.beat_schedule = {
    # Send reminders 3 days before rent is due — runs every morning at 8am
    'send-due-reminders-daily': {
        'task': 'apps.notifications.tasks.send_due_reminders_task',
        'schedule': crontab(hour=8, minute=0),
    },
    # Mark overdue schedules LATE and send late notices — runs daily at 9am
    'mark-overdue-and-notify-daily': {
        'task': 'apps.notifications.tasks.mark_overdue_and_notify_task',
        'schedule': crontab(hour=9, minute=0),
    },
}
