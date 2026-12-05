from django.urls import path

from . import views

app_name = "reportes"

urlpatterns = [
    path("organizacion/<int:organizacion_pk>/<str:formato>/", views.exportar, name="exportar"),
]
