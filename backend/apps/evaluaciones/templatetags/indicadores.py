"""Filtros de presentación para indicadores: formato y colores, sin cálculo."""
from django import template

from ..servicios.calculo import formatear_porcentaje
from ..servicios.dominio import Estado

register = template.Library()

# Clases de Bootstrap con contraste suficiente sobre fondo claro (RNF-07).
_CLASE_ESTADO = {
    Estado.NO_INICIADO: "text-bg-secondary",
    Estado.EN_INICIO: "text-bg-danger",
    Estado.EN_PROGRESO: "text-bg-warning",
    Estado.CASI_CONFORME: "text-bg-info",
    Estado.CONFORME: "text-bg-success",
    Estado.SIN_APLICABLES: "text-bg-light border",
}


@register.filter
def porcentaje(valor):
    return formatear_porcentaje(valor)


@register.filter
def clase_estado(estado):
    return _CLASE_ESTADO.get(Estado(estado), "text-bg-secondary")


@register.inclusion_tag("evaluaciones/_estado.html")
def insignia_estado(estado):
    estado = Estado(estado)
    return {"etiqueta": estado.etiqueta, "clase": _CLASE_ESTADO[estado]}
