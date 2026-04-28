from rest_framework import serializers
from .models import ThreatLog

class ThreatLogSerializer(serializers.ModelSerializer):
    
    # Read-only field -- computed, not stored
    severity_display = serializers.CharField(source='get_severity_display', read_only=True)
    
    class Meta:
        model = ThreatLog
        fields = ['id', 'source_ip', 'destination_ip', 'source_port', 'destination_port', 'protocol', 'threat_type', 'severity', 'severity_display', 'description', 'detected_at', 'is_resolved',]
        # These are set automatically -- API callers can't override them
        read_only_fields = ['id', 'detected_at']