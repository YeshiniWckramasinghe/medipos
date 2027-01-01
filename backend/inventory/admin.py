from django.contrib import admin

from .models import MedicineBatch, StockMovement


@admin.register(MedicineBatch)
class MedicineBatchAdmin(admin.ModelAdmin):
    list_display = (
        "medicine",
        "batch_number",
        "expiry_date",
        "quantity_available",
        "selling_price",
    )
    list_filter = ("expiry_date",)
    search_fields = ("batch_number", "medicine__name")
    readonly_fields = ("quantity_available",)


@admin.register(StockMovement)
class StockMovementAdmin(admin.ModelAdmin):
    list_display = ("batch", "movement_type", "quantity_change", "performed_by", "created_at")
    list_filter = ("movement_type",)

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False