import nmap
from django.utils import timezone
from .models import Host, OpenPort, ScanResult

# Ports that are suspicious if found open on an unexpected host
SUSPICIOUS_PORTS = {
    22: ('SSH Service Detected', 'LOW'),
    23: ('Telnet Detected', 'HIGHT'),   # Telnet is unecrypted - always bad
    3389: ('RDP Exposed', 'HIGH'),      # Remote Desktop - common attack vector
    445: ('SMB Exposed', 'HIGHT'),      # EtrnalBlue lives here
    1433: ('MSSQL Exposed', 'MEDIUM'),
    3306: ('MySQL Exposed', 'MEDIUM'),
    5432: ('PostgreSQL Exposed', 'MEDIUM'),
    6379: ('Redis Exposed', 'CRITICAL'), # Redis with no auth = full compromise
    27017: ('MongoDB Exposed', 'HIGH'),
    4444: ('Metasploit Default Port', 'CRITICAL'), # Common reverse shell port
    8080: ('Alternative HTTP Open', 'LOW'),
}

def run_scan(target: str, scan_id: int) -> dict:
    """
    Run an Namp scan against a target and store results.
    target: IP address, range (192.168.1.0/24), or hostname
    scan_id: the ScanResult pk to update with progress
    """
    from .models import ScanResult  # avoid circular import
    
    scan_record = ScanResult.objects.get(pk=scan_id)
    scan_record.status = ScanResult.Status.RUNNING
    scan_record.save()
    
    nm = nmap.PortScanner()
    
    try:
        # -sV: detect service versions
        # -0: OS detection (requires sudo)
        # --top-ports 100: scan the 100 most common ports (fast)
        nm.scan(hosts=target, arguments='-sV --top-ports 100')
        
        hosts_found = 0
        
        for ip in nm.all_hosts():
            host_data = nm[ip]
            
            # Only process hosts that are up
            if host_data.state() != 'up':
                continue
            
            hosts_found += 1
            
            # Get or create the Host record
            host, created = Host.objects.get_or_create(
                ip_address=ip,
                defaults={
                    'hostname': host_data.hostname(),
                    'os_fingerprint': _get_os(host_data),
                }
            )
            
            # Always update last_seen and hostname
            host.hostname = host_data.hostname() or host.hostname
            host.is_active = True
            
            # Clear old ports then store fresh ones
            host.open_ports.all().delete()
            
            for proto in host_data.all_protocols():
                for port, port_data in host_data[proto].items():
                    if port_data['state'] == 'open':
                        OpenPort.objects.create(
                            host=host,
                            port=port,
                            protocol=proto,
                            service=port_data.get('name', ''),
                            state='open'
                        )
                        # Check if this port is suspicious
                        # If yes, create a ThreatLog - which fires the WebSocket signal
                        _check_suspicious_port(host, port, proto, port_data)
                        
        # Mark scan complete
        scan_record.status = ScanResult.Status.COMPLETED
        scan_record.finished_at = timezone.now()
        scan_record.hosts_found = hosts_found
        scan_record.save()

        return {'status': 'completed', 'hosts_found': hosts_found}
    
    except Exception as e:
        scan_record.status = ScanResult.Status.FAILED
        scan_record.error = str(e)
        scan_record.finished_at = timezone.now()
        scan_record.save()
        return {'status': 'failed', 'error': str(e)}
    
def _check_suspicious_port(host, port, proto, port_data):
    """
    IF a discovered open port is in our suspicious list,
    automatically create a ThreatLog entry.
    This triggers the post_save signal which pushes a live alert.
    """
    
    if port not in SUSPICIOUS_PORTS:
        return
    from alerts.models import ThreatLog
    
    threat_type, severity = SUSPICIOUS_PORTS[port]
    service_name = port_data.get('name', 'unknown')
    
    ThreatLog.objects.create(
        source_ip=host.ip_address,
        destination_ip = host.ip_address,
        source_port = None,
        destination_port = port,
        protocol=proto.upper(),
        threat_type=threat_type,
        severity=severity,
        description=(
            f"Nmap scan discovered {service_name} running on port {port} "
            f"on host {host.ip_address}. "
            f"This port is flagged as a potential security risk."
        )
    )
    
def _get_os(host_data) -> str:
    """Extract OS guess from Nmap data if available."""
    try:
        osmatch = host_data['osmatch']
        if osmatch:
            return osmatch[0]['name']
    except (KeyError, IndexError):
        pass
    return ''