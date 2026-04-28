from django.db import models

# Create your models here.
class Host(models.Model):
    """Represents a discovered device on the network."""
    
    ip_address = models.GenericIPAddressField(unique=True)
    hostname = models.CharField(max_length=255, blank=True)
    os_fingerprint = models.CharField(max_length=255, blank=True)
    mac_address = models.CharField(max_length=17, blank=True)
    is_active = models.BooleanField(default=True)
    first_seen = models.DateTimeField(auto_now_add=True)
    last_seen = models.DateTimeField(auto_now=True) # updates every save
    
    class Meta:
        ordering = ['-last_seen']
        
    def __str__(self):
        return f"{self.ip_address} ({self.hostname or 'unknown'})"
    

class OpenPort(models.Model):
    """A port found open on a host during a scan."""
    
    class Protocol(models.TextChoices):
        TCP = 'tcp', 'TCP'
        UDP = 'udp', 'UDP'
        
    host = models.ForeignKey(Host, on_delete=models.CASCADE, related_name='open_ports')
    port = models.IntegerField()
    protocol = models.CharField(max_length=3, choices=Protocol.choices, default=Protocol.TCP)
    service = models.CharField(max_length=100, blank=True) # e.g. "ssh", "http"
    state = models.CharField(max_length=20, default='open')
    
    class Meta:
        unique_together = ['host', 'port', 'protocol']
        
    def __str__(self):
        return f"{self.host.ip_address}:{self.port}/{self.protocol}"
    
    
class ScanResult(models.Model):
    """A record of one Nmap scan run."""
    
    class Status(models.TextChoices):
        PENDING = 'PENDING', 'Pending'
        RUNNING = 'RUNNING', 'Running'
        COMPLETED = 'COMPLTETED', 'Completed'
        FAILED = 'FAILED', 'Failed'
    
    target = models.CharField(max_length=255) # IP, range, or hostname
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.PENDING)
    started_at = models.DateTimeField(auto_now_add=True)
    finished_at = models.DateTimeField(null=True, blank=True)
    hosts_found = models.IntegerField(default=0)
    raw_output = models.TextField(blank=True)   # Full Nmap XML output stored for reference
    error = models.TextField(blank=True)
    
    def __str__(self):
        return f"Scan({self.target}) - {self.status}"
    