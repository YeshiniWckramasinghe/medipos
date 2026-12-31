from rest_framework.routers import SimpleRouter

from .views import MedicineViewSet

router = SimpleRouter()
router.register("", MedicineViewSet, basename="medicine")

urlpatterns = router.urls