from django.conf import settings
from django.db import models
from django.db.models import F, Q
from django.utils import timezone

from medicines.models import Medicine


class MedicineBatch(models.Model):
    medicine = models.ForeignKey(
        Medicine, on_delete=models.PROTECT, related_name="batches"
    )
    batch_number = models.CharField(max_length=50)
    manufacture_date = models.DateField(null=True, blank=True)
    expiry_date = models.DateField()
    purchase_price = models.DecimalField(max_digits=10, decimal_places=2)
    selling_price = models.DecimalField(max_digits=10, decimal_places=2)
    # Only changed through StockMovement records (never edited directly).
    quantity_available = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name_plural = "medicine batches"
        # Earliest expiry first: this is the FEFO order.
        ordering = ["expiry_date", "id"]
        constraints = [
            models.UniqueConstraint(
                fields=["medicine", "batch_number"],
                name="unique_batch_number_per_medicine",
            ),
            models.CheckConstraint(
                condition=Q(manufacture_date__isnull=True)
                | Q(expiry_date__gt=F("manufacture_date")),
                name="batch_expiry_after_manufacture",
            ),
            models.CheckConstraint(
                condition=Q(purchase_price__gte=0) & Q(selling_price__gte=0),
                name="batch_prices_non_negative",
            ),
        ]
        indexes = [
            models.Index(fields=["expiry_date"]),
            models.Index(fields=["medicine", "expiry_date"]),
        ]

    def __str__(self):
        return f"{self.medicine.name} / {self.batch_number}"

    @property
    def is_expired(self):
        return self.expiry_date < timezone.localdate()

    @property
    def days_to_expiry(self):
        return (self.expiry_date - timezone.localdate()).days


class StockMovement(models.Model):
    class MovementType(models.TextChoices):
        OPENING = "OPENING", "Opening stock"
        PURCHASE = "PURCHASE", "Purchase received"
        SALE = "SALE", "Sale"
        RETURN = "RETURN", "Customer return"
        ADJUSTMENT = "ADJUSTMENT", "Manual adjustment"
        DAMAGED = "DAMAGED", "Damaged"
        EXPIRED = "EXPIRED", "Expired write-off"

    batch = models.ForeignKey(
        MedicineBatch, on_delete=models.PROTECT, related_name="movements"
    )
    movement_type = models.CharField(max_length=20, choices=MovementType.choices)
    # Positive = stock in, negative = stock out.
    quantity_change = models.IntegerField()
    reason = models.CharField(max_length=255, blank=True)
    performed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="stock_movements",
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at", "-id"]
        constraints = [
            models.CheckConstraint(
                condition=~Q(quantity_change=0),
                name="movement_quantity_not_zero",
            ),
        ]
        indexes = [
            models.Index(fields=["batch", "created_at"]),
            models.Index(fields=["movement_type"]),
        ]

    def __str__(self):
        return f"{self.movement_type} {self.quantity_change} ({self.batch})"