from django.urls import path

from . import views

app_name = "evaluaciones"

urlpatterns = [
    path("", views.tablero, name="tablero"),
    path("listas/", views.listas, name="listas"),
    path("listas/<int:norma_pk>/", views.lista_verificacion, name="lista_verificacion"),
    path("listas/<int:norma_pk>/marcar/<int:item_pk>/", views.marcar_item_vista, name="marcar_item"),
    path("listas/<int:norma_pk>/item/<int:item_pk>/", views.abrir_item_evidencias, name="abrir_item_evidencias"),
    path("organizacion/nueva/", views.registrar_organizacion, name="registrar_organizacion"),
    path("organizacion/<int:pk>/", views.tablero_organizacion, name="tablero_organizacion"),
    path("evaluacion/nueva/", views.crear_evaluacion_vista, name="crear_evaluacion"),
    path("evaluacion/<int:pk>/", views.detalle, name="detalle_evaluacion"),
    path("evaluacion/<int:pk>/cerrar/", views.cerrar_evaluacion_vista, name="cerrar_evaluacion"),
    path("evaluacion/<int:pk>/brechas/", views.brechas_evaluacion, name="brechas"),
    path("evaluacion/<int:evaluacion_pk>/item/<int:item_pk>/", views.item_evidencias, name="item_evidencias"),
    path("evidencia/<int:pk>/eliminar/", views.eliminar_evidencia_vista, name="eliminar_evidencia"),
    path("evidencia/<int:pk>/descargar/", views.descargar_evidencia, name="descargar_evidencia"),
    path(
        "organizacion/<int:organizacion_pk>/norma/<int:norma_pk>/historial/",
        views.historial_norma,
        name="historial",
    ),
]
