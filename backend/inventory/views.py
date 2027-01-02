from datetime import timedelta

from django.conf import settings
from django.utils import timezone
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import status, viewsets
from rest_framework.exceptions import ValidationError
from rest_framework.filters import OrderingFilter, SearchFilter
from rest_framework.response import Response
from rest_framework.views import APIView

from accounts.models import User
from accounts.permissions import roles_by_action

from . import services
from .models import MedicineBatch, StockMovement
from .serializers import (
    BatchSerializer,
    StockAdjustmentSerializer,
    StockMovementSerializer,
)

READ_ROLES = (User.Role.ADMIN, User.Role.PHARMACIST, User.Role.INVENTORY_MANAGER)
WRITE_ROLES = (User.Role.ADMIN, User.Role.INVENTORY_MANAGER)


class BatchViewSet(viewsets.ModelViewSet):
    """Batches are never deleted. Stock changes only through stock movements."""

    queryset = MedicineBatch.objects.select_related("medicine")
    serializer_class = BatchSerializer
    permission_classes = [roles_by_action(READ_ROLES, WRITE_ROLES)]
    http_method_names = ["get", "post", "patch", "head", "options"]
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ["medicine"]
    search_fields = [
        "batch_number",
        "medicine__name",
        "medicine__generic_name",
        "medicine__barcode",
    ]
    ordering_fields = ["expiry_date", "quantity_available", "created_at"]

    def get_queryset(self):
        queryset = super().get_queryset()
        params = self.request.query_params
        today = timezone.localdate()

        status_filter = params.get("status")
        if status_filter == "expired":
            queryset = queryset.filter(expiry_date__lt=today)
        elif status_filter == "valid":
            queryset = queryset.filter(expiry_date__gte=today)
        elif status_filter == "near_expiry":
            limit = today + timedelta(days=settings.NEAR_EXPIRY_DAYS)
            queryset = queryset.filter(expiry_date__gte=today, expiry_date__lte=limit)

        if params.get("in_stock") == "true":
            queryset = queryset.filter(quantity_available__gt=0)
        return queryset


class StockMovementViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = StockMovement.objects.select_related("batch__medicine", "performed_by")
    serializer_class = StockMovementSerializer
    permission_classes = [roles_by_action(READ_ROLES, ())]
    filter_backends = [DjangoFilterBackend, OrderingFilter]
    filterset_fields = ["batch", "movement_type"]
    ordering_fields = ["created_at"]


class StockAdjustmentView(APIView):
    """POST a manual stock adjustment (increase, decrease, damaged, expired)."""

    permission_classes = [roles_by_action(WRITE_ROLES, WRITE_ROLES)]

    def post(self, request):
        serializer = StockAdjustmentSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            movement = services.adjust_stock(
                user=request.user, **serializer.validated_data
            )
        except services.InsufficientStockError as error:
            raise ValidationError({"quantity": str(error)})
        return Response(
            StockMovementSerializer(movement).data, status=status.HTTP_201_CREATED
        )