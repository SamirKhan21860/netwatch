from rest_framework.routers import DefaultRouter
from .views import HostViewSet, ScaneResultViewSet

router = DefaultRouter()
router.register(r'hosts', HostViewSet, basename='host')
router.register(r'scans', ScaneResultViewSet, basename='scan')

urlpatterns = router.urls