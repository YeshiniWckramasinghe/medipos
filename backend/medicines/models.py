from django.db import models


class Category(models.Model):
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)

    class Meta:
        verbose_name_plural = "categories"
        ordering = ["name"]

    def __str__(self):
        return self.name


class Medicine(models.Model):
    class DosageForm(models.TextChoices):
        TABLET = "TABLET", "Tablet"
        CAPSULE = "CAPSULE", "Capsule"
        SYRUP = "SYRUP", "Syrup"
        INJECTION = "INJECTION", "Injection"
        CREAM = "CREAM", "Cream"
        OINTMENT = "OINTMENT", "Ointment"
        DROPS = "DROPS", "Drops"
        INHALER = "INHALER", "Inhaler"
        POWDER = "POWDER", "Powder"
        OTHER = "OTHER", "Other"

    class SellingUnit(models.TextChoices):
        PIECE = "PIECE", "Piece"
        STRIP = "STRIP", "Strip"
        BOTTLE = "BOTTLE", "Bottle"
        BOX = "BOX", "Box"
        TUBE = "TUBE", "Tube"
        VIAL = "VIAL", "Vial"

    category = models.ForeignKey(
        Category, on_delete=models.PROTECT, related_name="medicines"
    )
    name = models.CharField(max_length=200)
    generic_name = models.CharField(max_length=200, blank=True)
    brand_name = models.CharField(max_length=200, blank=True)
    strength = models.CharField(max_length=50, blank=True)
    dosage_form = models.CharField(
        max_length=20, choices=DosageForm.choices, default=DosageForm.TABLET
    )
    barcode = models.CharField(max_length=64, unique=True, null=True, blank=True)
    requires_prescription = models.BooleanField(default=False)
    reorder_level = models.PositiveIntegerField(default=10)
    selling_unit = models.CharField(
        max_length=20, choices=SellingUnit.choices, default=SellingUnit.PIECE
    )
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["name"]
        constraints = [
            models.UniqueConstraint(
                fields=["name", "strength", "dosage_form"],
                name="unique_medicine_variant",
            )
        ]
        indexes = [
            models.Index(fields=["name"]),
            models.Index(fields=["generic_name"]),
        ]

    def __str__(self):
        return f"{self.name} {self.strength}".strip()