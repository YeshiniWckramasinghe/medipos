from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/auth/", include("accounts.urls")),
    path("api/users/", include("accounts.user_urls")),
    path("api/categories/", include("medicines.category_urls")),
    path("api/medicines/", include("medicines.urls")),
    path("api/batches/", include("inventory.batch_urls")),
    path("api/inventory/", include("inventory.urls")),
]