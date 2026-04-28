from django.contrib import admin
from .models import Host, OpenPort, ScanResult
# Register your models here.

@admin.register(Host)
class HostAdmin(admin.ModelAdmin):
    list_display = ['ip_address', 'hostname', 'os_fingerprint', 'is_active', 'last_seen']
    search_fields = ['ip_address', 'hostname']
    
@admin.register(OpenPort)
class OpenPortAdmin(admin.ModelAdmin):
    list_display = ['host', 'port', 'protocol', 'service']
    list_filter = ['protocol', 'service']
    
@admin.register(ScanResult)
class ScanResultAdmin(admin.ModelAdmin):
    list_display = ['target', 'status', 'hosts_found', 'started_at', 'finished_at']
    list_filter = ['status']
    
    
    
