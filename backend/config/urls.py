"""Rutas principales del proyecto."""
from django.contrib import admin
from django.urls import include, path
from django.views.generic import RedirectView

urlpatterns = [
    # La portada de la biblioteca (M1) la define HU-04; mientras tanto se va al tablero.
    path("", RedirectView.as_view(pattern_name="evaluaciones:tablero", permanent=False), name="inicio"),
    path("admin/", admin.site.urls),
    path("cuentas/", include("apps.cuentas.urls")),
    path("tablero/", include("apps.evaluaciones.urls")),
    path("reportes/", include("apps.reportes.urls")),
]
