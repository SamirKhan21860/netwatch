from django.db import models

# Create your models here.
class ThreatLog(models.Model):
    
    # Severity levels a threat can have
    class Severity(models.TextChoices):
        LOW = 'LOW', 'Low'
        MEDIUM = 'MEDIUM', 'Medium'
        HIGH = 'HIGH', 'High'
        CRITICAL = 'CRITICAL', 'Critical'
    
    # Network details
    source_ip = models.GenericIPAddressField()
    destination_ip = models.GenericIPAddressField()
    source_port = models.IntegerField(null=True, blank=True)
    destination_port = models.IntegerField(null=True, blank=True)
    protocol = models.CharField(max_length=10) # TCP, UDP, ICMP
    
    # Threat details
    threat_type = models.CharField(max_length=100) # e.g "Port Scan", "SYN Flood"
    severity = models.CharField(max_length = 10, choices = Severity.choices, default = Severity.MEDIUM)
    description = models.TextField(blank = True)
    
    # Meta
    detected_at = models.DateTimeField(auto_now_add = True)
    is_resolved = models.BooleanField(default = False)
    
    class Meta:
        ordering = ['-detected_at'] # newest first
        
    def __str__(self):
        return f"[{self.severity} {self.threat_type} from {self.source_ip}]"