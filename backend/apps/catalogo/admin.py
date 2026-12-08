"""Administración de familias, normas, apartados e ítems (HU-21, RF-15).

Permite registrar nuevas familias de normas (ISO 9001, ISO/IEC 25010, etc.) sin
modificar el código fuente. Protege la integridad del historial impidiendo
eliminar normas con evaluaciones o ítems con respuestas registradas; en su lugar
ofrece acciones rápidas de desactivación (`activa=False` / `activo=False`).
"""
from django.contrib import admin
from django.db import models
from django.db.models import Count

from .models import Apartado, Familia, Item, Norma, Perfil, TipoDocumento


class TipoDocumentoInline(admin.TabularInline):
    model = TipoDocumento
    extra = 1
    fields = ("clave", "nombre", "orden")


class PerfilInline(admin.TabularInline):
    model = Perfil
    extra = 1
    fields = ("nombre", "orden")


class ApartadoInline(admin.TabularInline):
    model = Apartado
    extra = 1
    fields = ("codigo", "nombre", "tipo", "padre", "orden")
    fk_name = "norma"

    def formfield_for_foreignkey(self, db_field, request, **kwargs):
        if db_field.name == "padre" and request.resolver_match and request.resolver_match.kwargs.get("object_id"):
            kwargs["queryset"] = Apartado.objects.filter(norma_id=request.resolver_match.kwargs["object_id"])
        return super().formfield_for_foreignkey(db_field, request, **kwargs)


class ItemInline(admin.TabularInline):
    model = Item
    extra = 1
    fields = ("codigo", "enunciado", "producto_esperado", "rol_responsable", "orden", "activo")


@admin.register(Familia)
class FamiliaAdmin(admin.ModelAdmin):
    list_display = ("nombre", "cantidad_normas", "cantidad_perfiles")
    search_fields = ("nombre", "descripcion")
    inlines = (TipoDocumentoInline, PerfilInline)

    def get_queryset(self, request):
        return (
            super()
            .get_queryset(request)
            .annotate(_n_normas=Count("normas", distinct=True), _n_perfiles=Count("perfiles", distinct=True))
        )

    @admin.display(description="Normas", ordering="_n_normas")
    def cantidad_normas(self, obj):
        return obj._n_normas

    @admin.display(description="Perfiles", ordering="_n_perfiles")
    def cantidad_perfiles(self, obj):
        return obj._n_perfiles


@admin.register(TipoDocumento)
class TipoDocumentoAdmin(admin.ModelAdmin):
    list_display = ("nombre", "clave", "familia", "orden")
    list_filter = ("familia",)
    search_fields = ("nombre", "clave")


@admin.register(Perfil)
class PerfilAdmin(admin.ModelAdmin):
    list_display = ("nombre", "familia", "orden")
    list_filter = ("familia",)
    search_fields = ("nombre",)


@admin.action(description="Desactivar las normas seleccionadas")
def desactivar_normas(modeladmin, request, queryset):
    queryset.update(activa=False)


@admin.action(description="Activar las normas seleccionadas")
def activar_normas(modeladmin, request, queryset):
    queryset.update(activa=True)


@admin.register(Norma)
class NormaAdmin(admin.ModelAdmin):
    formfield_overrides = {models.URLField: {"assume_scheme": "https"}}
    list_display = ("codigo", "titulo", "familia", "tipo", "edicion", "tipo_acceso", "activa")
    list_filter = ("familia", "tipo", "tipo_acceso", "activa")
    search_fields = ("codigo", "titulo", "proposito", "introduccion")
    filter_horizontal = ("perfiles", "normas_vinculadas")
    inlines = (ApartadoInline,)
    actions = (desactivar_normas, activar_normas)
    fieldsets = (
        (None, {"fields": ("familia", "codigo", "titulo", "edicion", "tipo", "activa")}),
        ("Descripción", {"fields": ("proposito", "introduccion", "contenido_principal", "audiencia", "fuentes")}),
        ("Acceso oficial", {"fields": ("enlace_oficial", "tipo_acceso", "enlace_verificado_el")}),
        ("Relaciones", {"fields": ("perfiles", "normas_vinculadas")}),
    )

    def has_delete_permission(self, request, obj=None):
        if not super().has_delete_permission(request, obj):
            return False
        if obj is not None and (obj.evaluaciones.exists() or Item.objects.filter(apartado__norma=obj, respuestas__isnull=False).exists()):
            return False
        return True


@admin.register(Apartado)
class ApartadoAdmin(admin.ModelAdmin):
    list_display = ("codigo", "nombre", "norma", "padre", "tipo", "orden")
    list_filter = ("norma__familia", "norma", "tipo")
    search_fields = ("codigo", "nombre", "norma__codigo")
    inlines = (ItemInline,)

    def has_delete_permission(self, request, obj=None):
        if not super().has_delete_permission(request, obj):
            return False
        if obj is not None and (obj.hijos.exists() or obj.items.filter(respuestas__isnull=False).exists()):
            return False
        return True


@admin.action(description="Desactivar los ítems seleccionados (conserva historial)")
def desactivar_items(modeladmin, request, queryset):
    queryset.update(activo=False)


@admin.action(description="Activar los ítems seleccionados")
def activar_items(modeladmin, request, queryset):
    queryset.update(activo=True)


@admin.register(Item)
class ItemAdmin(admin.ModelAdmin):
    list_display = ("codigo", "norma_codigo", "apartado", "rol_responsable", "orden", "activo")
    list_filter = ("apartado__norma__familia", "apartado__norma", "activo")
    search_fields = ("codigo", "enunciado", "producto_esperado", "rol_responsable")
    actions = (desactivar_items, activar_items)

    @admin.display(description="Norma", ordering="apartado__norma__codigo")
    def norma_codigo(self, obj):
        return obj.apartado.norma.codigo

    def has_delete_permission(self, request, obj=None):
        if not super().has_delete_permission(request, obj):
            return False
        if obj is not None and obj.respuestas.exists():
            return False
        return True
