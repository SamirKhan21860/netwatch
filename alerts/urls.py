from rest_framework.routers import DefaultRouter
from .views import ThreatLogViewSet

router = DefaultRouter()
router.register(r'threats', ThreatLogViewSet, basename='threatlog')

urlpatterns = router.urls