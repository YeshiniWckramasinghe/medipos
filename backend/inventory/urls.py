from django.urls import path
from rest_framework.routers import SimpleRouter

from .views import StockAdjustmentView, StockMovementViewSet

router = SimpleRouter()
router.register("movements", StockMovementViewSet, basename="stock-movement")

urlpatterns = [
    path("adjustments/", StockAdjustmentView.as_view(), name="stock-adjustment"),
    *router.urls,
]