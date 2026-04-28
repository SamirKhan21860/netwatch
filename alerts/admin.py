from django.contrib import admin
from .models import ThreatLog

# Register your models here.
@admin.register(ThreatLog)
class ThreatLogAdmin(admin.ModelAdmin):
    list_display = ['threat_type', 'severity', 'source_ip', 'destination_ip', 'protocol', 'detected_at', 'is_resolved']
    list_filter = ['severity', 'protocol', 'is_resolved']
    search_fields = ['source_ip', 'destination_ip', 'threat_type']
    
    
