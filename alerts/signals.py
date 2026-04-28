from django.db.models.signals import post_save
from django.dispatch import receiver
from channels.layers import get_channel_layer
from asgiref.sync import async_to_sync
from .models import ThreatLog

@receiver(post_save, sender=ThreatLog)
def broadcast_new_alert(sender, instance, created, **kwargs):
    """
    Fires automatically every time a ThreatLog is saved.
    If it's a new record (created=True), broadcast it to all
    connected WebSocket dashboards via the channel layer.
    """
    
    if not created:
        return  # only broadcast NEW threats, not updates
    
    channel_layer = get_channel_layer()
    
    # Build the alert payload - what the browser will receive
    alert_data = {
        'id': instance.pk,
        'source_ip': instance.source_ip,
        'destination_ip': instance.destination_ip,
        'source_port': instance.source_port,
        'destination_port': instance.destination_port,
        'protocol': instance.protocol,
        'threat_type': instance.threat_type,
        'severity': instance.severity,
        'description': instance.description,
        'detected_at': str(instance.detected_at),
    }
    
    # async_to_sync lets us call async channel layer code form
    # synchronous Django singal code. Signals are sync; channel
    # layer is async. This bridge connects them.
    async_to_sync(channel_layer.group_send)('alerts', {
        'type': 'new_alert',    # triggers AlertConsumer.new_alert()
        'alert': alert_data,
    })
    