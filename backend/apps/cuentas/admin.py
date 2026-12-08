"""Administración de usuarios y roles (HU-22, RF-15).

Usa el panel de Django: alta, edición y baja con contraseña cifrada. Solo entra el rol
administrador (ver Usuario.save y Usuario.has_perm); el formulario muestra el rol y oculta
los permisos y grupos de Django, que el sistema no usa.
"""
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import Usuario

admin.site.site_header = "Administración de iso_board_29110"
admin.site.site_title = "iso_board_29110"
admin.site.index_title = "Contenido, organizaciones y usuarios"


@admin.register(Usuario)
class UsuarioAdmin(UserAdmin):
    list_display = ("username", "email", "first_name", "last_name", "rol", "is_active", "last_login")
    list_filter = ("rol", "is_active")
    search_fields = ("username", "email", "first_name", "last_name")
    readonly_fields = ("last_login", "date_joined")
    fieldsets = (
        (None, {"fields": ("username", "password")}),
        ("Datos personales", {"fields": ("first_name", "last_name", "email")}),
        ("Acceso", {"fields": ("rol", "is_active"), "description": "Desactive el usuario en lugar de eliminarlo si tiene evaluaciones."}),
        ("Fechas", {"fields": ("last_login", "date_joined")}),
    )
    add_fieldsets = (
        (None, {"classes": ("wide",), "fields": ("username", "email", "rol", "password1", "password2")}),
    )
