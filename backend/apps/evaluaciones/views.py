"""Vistas del tablero (HU-17), del historial (HU-19) y del registro de organizaciones (HU-11) de la lista de verificación (HU-12) y de las brechas (HU-18).

Capa de presentación: obtiene objetos, llama a los servicios y renderiza. No
calcula porcentajes ni estados.
"""
from django.contrib import messages
from django.core.exceptions import PermissionDenied
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render

from apps.catalogo.models import Norma
from apps.catalogo.servicios.lista import arbol_lista
from apps.cuentas.decoradores import requiere_permiso
from apps.cuentas.permisos import Accion

from .forms import LIMITE_PERSONAS_VSE, ComparacionForm, OrganizacionForm
from .models import Evaluacion, Organizacion
from .servicios.resultados import brechas
from .servicios.comparacion import comparar_evaluaciones, historial, serie_historial
from .servicios.tablero import detalle_evaluacion, resumen_organizacion, resumenes_organizaciones


@requiere_permiso(Accion.CONSULTAR)
def tablero(request):
    contexto = {"resumenes": resumenes_organizaciones(), "puede_evaluar": request.user.puede(Accion.EVALUAR)}
    return render(request, "evaluaciones/tablero.html", contexto)


@requiere_permiso(Accion.EVALUAR)
def registrar_organizacion(request):
    form = OrganizacionForm(request.POST or None)
    if form.is_valid():
        organizacion = form.save()
        messages.success(request, f"Organización «{organizacion.nombre}» registrada.")
        if form.supera_limite_vse:
            messages.warning(
                request,
                f"El equipo tiene más de {LIMITE_PERSONAS_VSE} personas; la ISO/IEC 29110 está pensada para entidades muy pequeñas.",
            )
        return redirect("evaluaciones:tablero_organizacion", organizacion.pk)
    return render(request, "evaluaciones/organizacion_form.html", {"form": form})


@requiere_permiso(Accion.CONSULTAR)
def listas(request):
    normas = Norma.objects.filter(activa=True).select_related("familia")
    return render(request, "evaluaciones/listas.html", {"normas": normas})


@requiere_permiso(Accion.CONSULTAR)
def lista_verificacion(request, norma_pk):
    norma = get_object_or_404(Norma.objects.select_related("familia"), pk=norma_pk)
    arbol = arbol_lista(norma)
    contexto = {"norma": norma, "arbol": arbol, "total_items": sum(n.total_items for n in arbol)}
    return render(request, "evaluaciones/lista_verificacion.html", contexto)


@requiere_permiso(Accion.CONSULTAR)
def tablero_organizacion(request, pk):
    organizacion = get_object_or_404(Organizacion.objects.select_related("perfil_objetivo"), pk=pk)
    return render(request, "evaluaciones/tablero_organizacion.html", {"resumen": resumen_organizacion(organizacion)})


@requiere_permiso(Accion.CONSULTAR)
def detalle(request, pk):
    evaluacion = get_object_or_404(Evaluacion.objects.select_related("organizacion", "norma", "evaluador"), pk=pk)
    return render(request, "evaluaciones/detalle_evaluacion.html", {"detalle": detalle_evaluacion(evaluacion)})


@requiere_permiso(Accion.CONSULTAR)
def brechas_evaluacion(request, pk):
    """Lista las brechas (NC o P) y permite registrar o editar su acción de mejora (RF-12)."""
    evaluacion = get_object_or_404(Evaluacion.objects.select_related("organizacion", "norma"), pk=pk)
    puede_editar = request.user.puede(Accion.EVALUAR) and not evaluacion.cerrada
    if request.method == "POST":
        if not puede_editar:
            raise PermissionDenied
        try:
            respuesta_pk = int(request.POST.get("respuesta", ""))
        except ValueError:
            raise Http404
        # Solo respuestas de esta evaluación que sean brecha: no se edita nada más por esta vía.
        respuesta = get_object_or_404(brechas(evaluacion), pk=respuesta_pk)
        respuesta.accion_mejora = request.POST.get("accion_mejora", "").strip()
        respuesta.save(update_fields=["accion_mejora"])
        messages.success(request, f"Acción de mejora de {respuesta.item.codigo} guardada.")
        return redirect(f"{request.path}#brecha-{respuesta.pk}")
    contexto = {"evaluacion": evaluacion, "brechas": brechas(evaluacion), "puede_editar": puede_editar}
    return render(request, "evaluaciones/brechas.html", contexto)


@requiere_permiso(Accion.CONSULTAR)
def historial_norma(request, organizacion_pk, norma_pk):
    organizacion = get_object_or_404(Organizacion, pk=organizacion_pk)
    norma = get_object_or_404(Norma, pk=norma_pk)
    puntos = historial(organizacion, norma)
    evaluaciones = Evaluacion.objects.filter(organizacion=organizacion, norma=norma).select_related("evaluador")

    form = ComparacionForm(request.GET or None, evaluaciones=evaluaciones)
    resultado = None
    if form.is_valid():
        resultado = comparar_evaluaciones(form.cleaned_data["anterior"], form.cleaned_data["posterior"])

    contexto = {
        "organizacion": organizacion,
        "norma": norma,
        "puntos": puntos,
        "grafico": serie_historial(puntos),
        "form": form,
        "resultado": resultado,
    }
    return render(request, "evaluaciones/historial.html", contexto)
