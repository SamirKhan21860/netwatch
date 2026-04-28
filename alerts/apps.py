from django.apps import AppConfig


class AlertsConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'alerts'

    def ready(self):
        # Import signals module so the @receiver decorators register
        # This runs once when Django starts up
        import alerts.signals