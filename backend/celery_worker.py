from app import create_app, create_celery_app
from celery.schedules import crontab

flask_app = create_app()
celery_app = create_celery_app(flask_app)

celery_app.conf.beat_schedule = {
    'send-daily-reminders': {
        'task': 'app.tasks.send_daily_reminders',
        'schedule': crontab(hour=4, minute=00),
    },
    'send-monthly-reports': {
        'task': 'app.tasks.send_monthly_activity_report',
        'schedule': crontab(day_of_month=1, hour=0, minute=0),
    },
}

