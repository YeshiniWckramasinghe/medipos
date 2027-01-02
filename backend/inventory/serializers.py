from django.utils import timezone
from rest_framework import serializers

from . import services
from .models import MedicineBatch, StockMovement


class BatchSerializer(serializers.ModelSerializer):
    medicine_name = serializers.CharField(source="medicine.name", read_only=True)
    is_expired = serializers.BooleanField(read_only=True)
    days_to_expiry = serializers.IntegerField(read_only=True)
    # Used only when creating a batch (opening stock).
    initial_quantity = serializers.IntegerField(
        write_only=True, min_value=0, required=False
    )

    class Meta:
        model = MedicineBatch
        fields = [
            "id",
            "medicine",
            "medicine_name",
            "batch_number",
            "manufacture_date",
            "expiry_date",
            "purchase_price",
            "selling_price",
            "quantity_available",
            "initial_quantity",
            "is_expired",
            "days_to_expiry",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["quantity_available", "created_at", "updated_at"]
        extra_kwargs = {
            "purchase_price": {"min_value": 0},
            "selling_price": {"min_value": 0},
        }

    def validate_medicine(self, medicine):
        if not medicine.is_active:
            raise serializers.ValidationError("This medicine is deactivated.")
        return medicine

    def validate(self, attrs):
        if self.instance is None:
            if "initial_quantity" not in attrs:
                raise serializers.ValidationError(
                    {"initial_quantity": "This field is required."}
                )
            if attrs["expiry_date"] <= timezone.localdate():
                raise serializers.ValidationError(
                    {"expiry_date": "Cannot add a batch that is already expired."}
                )
        else:
            if "initial_quantity" in attrs:
                raise serializers.ValidationError(
                    {"initial_quantity": "Stock quantity cannot be edited here. Use a stock adjustment."}
                )
            if "medicine" in attrs and attrs["medicine"] != self.instance.medicine:
                raise serializers.ValidationError(
                    {"medicine": "The medicine of a batch cannot be changed."}
                )

        manufacture = attrs.get(
            "manufacture_date", getattr(self.instance, "manufacture_date", None)
        )
        expiry = attrs.get("expiry_date", getattr(self.instance, "expiry_date", None))
        if manufacture and expiry and manufacture >= expiry:
            raise serializers.ValidationError(
                {"expiry_date": "Expiry date must be after the manufacturing date."}
            )
        return attrs

    def create(self, validated_data):
        quantity = validated_data.pop("initial_quantity")
        return services.create_batch(
            user=self.context["request"].user, quantity=quantity, **validated_data
        )

    def update(self, instance, validated_data):
        validated_data.pop("initial_quantity", None)
        return super().update(instance, validated_data)


class StockMovementSerializer(serializers.ModelSerializer):
    batch_number = serializers.CharField(source="batch.batch_number", read_only=True)
    medicine_name = serializers.CharField(
        source="batch.medicine.name", read_only=True
    )
    performed_by_name = serializers.CharField(
        source="performed_by.username", read_only=True
    )

    class Meta:
        model = StockMovement
        fields = [
            "id",
            "batch",
            "batch_number",
            "medicine_name",
            "movement_type",
            "quantity_change",
            "reason",
            "performed_by",
            "performed_by_name",
            "created_at",
        ]
        read_only_fields = fields


class StockAdjustmentSerializer(serializers.Serializer):
    batch = serializers.PrimaryKeyRelatedField(queryset=MedicineBatch.objects.all())
    adjustment_type = serializers.ChoiceField(choices=list(services.ADJUSTMENT_TYPES))
    quantity = serializers.IntegerField(min_value=1)
    reason = serializers.CharField(min_length=3, max_length=255)

    def validate(self, attrs):
        batch = attrs["batch"]
        kind = attrs["adjustment_type"]
        if kind == "EXPIRED" and not batch.is_expired:
            raise serializers.ValidationError(
                {"adjustment_type": "Only expired batches can be written off as expired."}
            )
        # Friendly early check. The real check happens again under the row lock.
        if kind != "INCREASE" and attrs["quantity"] > batch.quantity_available:
            raise serializers.ValidationError(
                {"quantity": f"Only {batch.quantity_available} in stock for this batch."}
            )
        return attrs