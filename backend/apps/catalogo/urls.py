from django.urls import path

from . import views

app_name = "catalogo"

urlpatterns = [
    path("", views.biblioteca, name="biblioteca"),
    path("buscar/", views.buscar, name="buscar"),
    path("guia/", views.guia, name="guia"),
    path("mapa/", views.mapa, name="mapa"),
    path("normas/<str:codigo>/", views.ficha_norma, name="ficha"),
]
