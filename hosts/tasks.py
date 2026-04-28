from celery import shared_task
from django.utils import timezone


@shared_task(bind=True)
def run_scan_task(self, scan_id: int, target: str):
    """
    Celery task: runs an Nmap scan in the background.
    
    bind=True gives us access to `self` - the task instance.
    This lets us update the task state and handle retries.
    
    This function runs inside the Celery WORKER process,
    completely separeate from the Django server process.
    """
    from .models import ScanResult
    from .scanner import run_scan
    
    # Update task state so the API can report "scan is running"
    self.update_state(state='PROGRESS', meta={'target': target})
    
    try:
        result = run_scan(target, scan_id)
        return result
    
    except Exception as exc:
        # If the scan crashes, mark it failed in the database
        try:
            scan = ScanResult.objects.get(pk=scan_id)
            scan.status = ScanResult.Status.FAILED
            scan.error = str(exc)
            scan.finished_at = timezone.now()
            scan.save()
        except ScanResult.DoesNotExist:
            pass
        # Re-raise so Celery marks the task as FAILED too
        raise exc
    