from django.db import transaction

from .models import MedicineBatch, StockMovement

MovementType = StockMovement.MovementType

# adjustment type -> (movement type, sign). Sign is +1 for stock in, -1 for stock out.
ADJUSTMENT_TYPES = {
    "INCREASE": (MovementType.ADJUSTMENT, 1),
    "DECREASE": (MovementType.ADJUSTMENT, -1),
    "DAMAGED": (MovementType.DAMAGED, -1),
    "EXPIRED": (MovementType.EXPIRED, -1),
}


class InsufficientStockError(Exception):
    """Raised when a change would make a batch's stock negative."""


@transaction.atomic
def create_batch(*, user, quantity, **batch_data):
    """Create a batch and log its opening stock in ONE transaction."""
    batch = MedicineBatch.objects.create(quantity_available=quantity, **batch_data)
    if quantity > 0:
        StockMovement.objects.create(
            batch=batch,
            movement_type=MovementType.OPENING,
            quantity_change=quantity,
            reason="Opening stock",
            performed_by=user,
        )
    return batch


@transaction.atomic
def apply_stock_change(*, batch_id, quantity_change, movement_type, reason, user):
    """The ONLY place that changes a batch's stock (besides creating the batch).

    1. Lock the batch row so nobody else can change it at the same time.
    2. Refuse if the new quantity would be negative.
    3. Update the quantity and write the movement record (same transaction).
    """
    batch = MedicineBatch.objects.select_for_update().get(pk=batch_id)

    new_quantity = batch.quantity_available + quantity_change
    if new_quantity < 0:
        raise InsufficientStockError(
            f"Only {batch.quantity_available} in stock for batch {batch.batch_number}."
        )

    batch.quantity_available = new_quantity
    batch.save(update_fields=["quantity_available", "updated_at"])

    return StockMovement.objects.create(
        batch=batch,
        movement_type=movement_type,
        quantity_change=quantity_change,
        reason=reason,
        performed_by=user,
    )


def adjust_stock(*, user, batch, adjustment_type, quantity, reason):
    movement_type, sign = ADJUSTMENT_TYPES[adjustment_type]
    return apply_stock_change(
        batch_id=batch.pk,
        quantity_change=sign * quantity,
        movement_type=movement_type,
        reason=reason,
        user=user,
    )