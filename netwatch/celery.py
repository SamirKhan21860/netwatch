import os
from celery import Celery

# Tell Celery where Django's settings are
# Same as what manage.py does - sets the environment variable
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'netwatch.settings')

# Create the Celery application
# 'netwatch' is just the name - matches your project name
app = Celery('netwatch')

# Load Celery config from Django settings
# namespace='CELERY' means only settings starting with CELERY_ are used
# e.g. CELERY_BROKER_URL, CELERY_RESULT_BACKEND
app.config_from_object('django.conf:settings', namespace='CELERY')

# Auto-discover tasks.py in every installed app
# So when you create hosts/tasks.py, Celery finds it automatically
app.autodiscover_tasks()
