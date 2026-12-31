from django.db.models import ProtectedError
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import viewsets
from rest_framework.exceptions import ValidationError
from rest_framework.filters import OrderingFilter, SearchFilter

from accounts.models import User
from accounts.permissions import read_all_write_roles

from .models import Category, Medicine
from .serializers import CategorySerializer, MedicineSerializer


class CategoryViewSet(viewsets.ModelViewSet):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    permission_classes = [read_all_write_roles(User.Role.ADMIN)]
    pagination_class = None

    def destroy(self, request, *args, **kwargs):
        try:
            return super().destroy(request, *args, **kwargs)
        except ProtectedError:
            raise ValidationError("Cannot delete a category that has medicines.")


class MedicineViewSet(viewsets.ModelViewSet):
    """Medicines are deactivated (is_active=false), never deleted."""

    queryset = Medicine.objects.select_related("category")
    serializer_class = MedicineSerializer
    permission_classes = [
        read_all_write_roles(
            User.Role.ADMIN, User.Role.PHARMACIST, User.Role.INVENTORY_MANAGER
        )
    ]
    http_method_names = ["get", "post", "patch", "head", "options"]
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ["category", "is_active", "requires_prescription", "dosage_form"]
    search_fields = ["name", "generic_name", "brand_name", "barcode"]
    ordering_fields = ["name", "created_at"]