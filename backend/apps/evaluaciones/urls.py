from django.urls import path

from . import views

app_name = "evaluaciones"

urlpatterns = [
    path("", views.tablero, name="tablero"),
    path("listas/", views.listas, name="listas"),
    path("listas/<int:norma_pk>/", views.lista_verificacion, name="lista_verificacion"),
    path("organizacion/nueva/", views.registrar_organizacion, name="registrar_organizacion"),
    path("organizacion/<int:pk>/", views.tablero_organizacion, name="tablero_organizacion"),
    path("evaluacion/<int:pk>/", views.detalle, name="detalle_evaluacion"),
    path("evaluacion/<int:pk>/brechas/", views.brechas_evaluacion, name="brechas"),
    path(
        "organizacion/<int:organizacion_pk>/norma/<int:norma_pk>/historial/",
        views.historial_norma,
        name="historial",
    ),
]
