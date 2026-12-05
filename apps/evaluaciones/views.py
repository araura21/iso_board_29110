"""Vistas del tablero (HU-17) y del historial (HU-19).

Capa de presentación: obtiene objetos, llama a los servicios y renderiza. No
calcula porcentajes ni estados.
"""
from django.shortcuts import get_object_or_404, render

from apps.catalogo.models import Norma
from apps.cuentas.decoradores import requiere_permiso
from apps.cuentas.permisos import Accion

from .forms import ComparacionForm
from .models import Evaluacion, Organizacion
from .servicios.comparacion import comparar_evaluaciones, historial, serie_historial
from .servicios.tablero import detalle_evaluacion, resumen_organizacion, resumenes_organizaciones


@requiere_permiso(Accion.CONSULTAR)
def tablero(request):
    return render(request, "evaluaciones/tablero.html", {"resumenes": resumenes_organizaciones()})


@requiere_permiso(Accion.CONSULTAR)
def tablero_organizacion(request, pk):
    organizacion = get_object_or_404(Organizacion.objects.select_related("perfil_objetivo"), pk=pk)
    return render(request, "evaluaciones/tablero_organizacion.html", {"resumen": resumen_organizacion(organizacion)})


@requiere_permiso(Accion.CONSULTAR)
def detalle(request, pk):
    evaluacion = get_object_or_404(Evaluacion.objects.select_related("organizacion", "norma", "evaluador"), pk=pk)
    return render(request, "evaluaciones/detalle_evaluacion.html", {"detalle": detalle_evaluacion(evaluacion)})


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
