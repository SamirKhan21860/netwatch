from rest_framework import serializers
from .models import Host, OpenPort, ScanResult


class OpenPortSerializer(serializers.ModelSerializer):
    class Meta: 
        model = OpenPort
        fields = ['id', 'port', 'protocol', 'service', 'state']
        
        
class HostSerializer(serializers.ModelSerializer):
    open_ports = OpenPortSerializer(many=True, read_only=True)
    port_count = serializers.SerializerMethodField()
    
    class Meta:
        model = Host
        fields = ['id', 'ip_address', 'hostname', 'os_fingerprint', 'mac_address', 'is_active', 'first_seen', 'last_seen', 'open_ports', 'port_count']
        
    def get_port_count(self, obj):
        return obj.open_ports.count()
    
    
class ScanResultSerializer(serializers.ModelSerializer):
    class Meta:
        model = ScanResult
        fields = ['id', 'target', 'status', 'started_at', 'finished_at', 'hosts_found', 'error']
        read_only_fields = ['status', 'started_at', 'finished_at', 'hosts_found', 'error']
        
        