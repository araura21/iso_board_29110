"""Rutas principales del proyecto."""
from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    # La portada es la biblioteca (M1, HU-04).
    path("", include("apps.catalogo.urls")),
    path("admin/", admin.site.urls),
    path("cuentas/", include("apps.cuentas.urls")),
    path("tablero/", include("apps.evaluaciones.urls")),
    path("reportes/", include("apps.reportes.urls")),
]
