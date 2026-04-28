# from django.shortcuts import render
from rest_framework import viewsets, filters
from rest_framework.decorators import action
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from authentication.permissions import IsAnalystOrAdmin
from .models import ThreatLog
from .serializers import ThreatLogSerializer


# Create your views here.
class ThreatLogViewSet(viewsets.ModelViewSet):
    """
    Full CRUD API for threat logs.
    Supports filtering, searching, and ordering.    
    """
    queryset = ThreatLog.objects.all()
    serializer_class = ThreatLogSerializer
    permission_classes = [IsAnalystOrAdmin]
    
    # Built-in filtering + searching
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['severity', 'protocol', 'is_resolved', 'threat_type']
    search_fields = ['source_ip', 'destination_ip', 'threat_type', 'description', 'protocol'] # search_fields are for so you can search threats by field (built-in features)
    ordering_fields = ['detected_at', 'severity']
    ordering = ['-detected_at'] # default: newest first
    
    # Custom endpoint : /api/threats/unresolved
    @action(detail=False, methods=['get'])
    def unresolved(self, request):
        qs = ThreatLog.objects.filter(is_resolved=False)
        serializer = self.get_serializer(qs, many=True)
        return Response(serializer.data)
    
    # Custom endpoint: /api/threats/summary/
    @action(detail=False, methods=['get'])
    def summary(self, request):
        return Response({
            'total': ThreatLog.objects.count(),
            'critical': ThreatLog.objects.filter(severity='CRITICAL').count(),
            'high': ThreatLog.objects.filter(severity='HIGH').count(),
            'medium': ThreatLog.objects.filter(severity='MEDIUM').count(),
            'low': ThreatLog.objects.filter(severity='LOW').count(),
            'unresolved': ThreatLog.objects.filter(is_resolved=False).count(),
        })
