from rest_framework import serializers

from .models import Category, Medicine


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ["id", "name", "description"]


class MedicineSerializer(serializers.ModelSerializer):
    category_name = serializers.CharField(source="category.name", read_only=True)

    class Meta:
        model = Medicine
        fields = [
            "id",
            "category",
            "category_name",
            "name",
            "generic_name",
            "brand_name",
            "strength",
            "dosage_form",
            "barcode",
            "requires_prescription",
            "reorder_level",
            "selling_unit",
            "is_active",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["created_at", "updated_at"]

    def validate_barcode(self, value):
        # Empty barcode is stored as NULL so many medicines can have no barcode.
        return value or None