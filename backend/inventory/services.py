from django.db import transaction

from .models import MedicineBatch, StockMovement


@transaction.atomic
def create_batch(*, user, quantity, **batch_data):
    """Create a batch and log its opening stock in ONE transaction.

    If anything fails, both the batch and the movement are rolled back.
    """
    batch = MedicineBatch.objects.create(quantity_available=quantity, **batch_data)
    if quantity > 0:
        StockMovement.objects.create(
            batch=batch,
            movement_type=StockMovement.MovementType.OPENING,
            quantity_change=quantity,
            reason="Opening stock",
            performed_by=user,
        )
    return batch