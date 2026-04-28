"""
ASGI config for netwatch project.

It exposes the ASGI callable as a module-level variable named ``application``.

For more information on this file, see
https://docs.djangoproject.com/en/6.0/howto/deployment/asgi/
"""

import os

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'netwatch.settings')

from django.core.asgi import get_asgi_application
from channels.routing import ProtocolTypeRouter, URLRouter
from channels.auth import AuthMiddlewareStack
import alerts.routing # we'll create this next


application = ProtocolTypeRouter({
    # Normal HTTP requests still go through Django as usual
    "http": get_asgi_application(),
    
    # WebSocket connections go through Django as well
    # AuthMiddlewareStack reads the token from the connection
    # and populates request.user - same as HTTP auth
    "websocket": AuthMiddlewareStack(
        URLRouter(
            alerts.routing.websocket_urlpatterns
        )
    ),
})
