# from django.shortcuts import render
from rest_framework import viewsets, filters, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from authentication.permissions import IsAnalystOrAdmin, IsAdminGroup
from .models import Host, ScanResult
from .serializers import HostSerializer, ScanResultSerializer
from .scanner import run_scan
from .tasks import run_scan_task

# Create your views here.

class HostViewSet(viewsets.ModelViewSet):
    queryset = Host.objects.all()
    serializer_class = HostSerializer
    permission_classes = [IsAnalystOrAdmin] # analysts can read hosts
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['is_active']
    search_fields = ['ip_address', 'hostname', 'os_fingerprint']
    ordering_fields = ['last_seen', 'ip_address']
    

class ScaneResultViewSet(viewsets.ModelViewSet):
    queryset = ScanResult.objects.all().order_by('-started_at')
    serializer_class = ScanResultSerializer
    permission_classes = [IsAdminGroup]   # only admins can launch scans
    
    @action(detail=False, methods=['post'])
    def launch(self, request):
        """
        POST /api/scans/launch/
        Body: { "target": "192.168.1.1" }
        Creates a ScanResult and runs the scan immediately.
        """
        target = request.data.get('target')
        if not target:
            return Response({ 'error': 'target is required' }, status=status.HTTP_400_BAD_REQUEST)
        
        # Create the scan recode first
        scan = ScanResult.objects.create(target=target)
        
        # .delay() sends the task to Redis queue and returns IMMEDIATELY
        # The worker picks it up and runs it in the background
        # The server is free the instant this line executes
        run_scan_task.delay(scan.pk, target)
        
        # Return 202 Accepted - "we got it, it's running, check back later"
        # 202 is the correct HTTP status for async operations
        # (201 Created is for synchronous creation)
        serializer = self.get_serializer(scan)
        return Response(
            serializer.data,
            status=status.HTTP_202_ACCEPTED
        )
        
        # # Run the scan (synchronous fro now - Celery in lesson 6)
        # result = run_scan(target, scan.pk)
        
        # # Return updated scan record
        # scan.refresh_from_db()
        # serializer = self.get_serializer(scan)
        # return Response(serializer.data)