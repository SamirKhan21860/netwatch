# This makes sure Celery is always imported when Django starts
# so the @shared_task decorator works correctly acroos all apps
from .celery import app as celery_app

__all__ = ('celery_app',)