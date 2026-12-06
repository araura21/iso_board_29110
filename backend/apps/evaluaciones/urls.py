from django.urls import path

from . import views

app_name = "evaluaciones"

urlpatterns = [
    path("", views.tablero, name="tablero"),
    path("organizacion/<int:pk>/", views.tablero_organizacion, name="tablero_organizacion"),
    path("evaluacion/<int:pk>/", views.detalle, name="detalle_evaluacion"),
    path(
        "organizacion/<int:organizacion_pk>/norma/<int:norma_pk>/historial/",
        views.historial_norma,
        name="historial",
    ),
]
