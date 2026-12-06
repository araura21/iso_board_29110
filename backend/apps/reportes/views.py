"""Descarga del reporte de estado (HU-20). Permiso EXPORTAR según RN-04."""
from django.http import Http404, HttpResponse
from django.shortcuts import get_object_or_404
from django.utils import timezone
from django.utils.text import slugify

from apps.cuentas.decoradores import requiere_permiso
from apps.cuentas.permisos import Accion
from apps.evaluaciones.models import Organizacion

from .servicios.datos import construir_reporte
from .servicios.exportadores import FormatoNoSoportado, obtener_exportador


@requiere_permiso(Accion.EXPORTAR)
def exportar(request, organizacion_pk, formato):
    try:
        exportador = obtener_exportador(formato)
    except FormatoNoSoportado:
        raise Http404("Formato no soportado")
    organizacion = get_object_or_404(Organizacion.objects.select_related("perfil_objetivo"), pk=organizacion_pk)

    reporte = construir_reporte(organizacion, generado_por=request.user.nombre_visible)
    nombre = f"estado-{slugify(organizacion.nombre)}-{timezone.localdate():%Y%m%d}.{exportador.extension}"
    respuesta = HttpResponse(exportador.exportar(reporte), content_type=exportador.tipo_contenido)
    respuesta["Content-Disposition"] = f'attachment; filename="{nombre}"'
    return respuesta
