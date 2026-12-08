"""Vistas de la biblioteca digital (M1, M2, M3).

Capa de presentación: consulta datos y renderiza. No calcula cumplimiento ni estados.
"""
from django.db.models import Prefetch, Q
from django.shortcuts import get_object_or_404, render

from apps.cuentas.decoradores import requiere_permiso
from apps.cuentas.permisos import Accion

from .models import Apartado, Familia, Item, Norma, TipoDocumento


def _familia_actual(request=None):
    """Devuelve la familia seleccionada por parámetro `?familia=<id>` o la primera registrada."""
    if request is not None:
        param = request.GET.get("familia", "").strip()
        if param.isdigit():
            elegida = Familia.objects.filter(pk=int(param)).first()
            if elegida is not None:
                return elegida
    return Familia.objects.order_by("id").first()


def _tipos_con_normas(familia):
    normas = Norma.objects.filter(activa=True).select_related("tipo", "familia").prefetch_related("perfiles")
    if familia:
        normas = normas.filter(familia=familia)
    return (
        TipoDocumento.objects.filter(familia=familia)
        .prefetch_related(Prefetch("normas", queryset=normas))
        .order_by("orden", "nombre")
        if familia
        else []
    )


def _agrupar_normas(familia):
    """Agrupa normas activas por tipo de documento (RF-01)."""
    grupos = []
    for tipo in _tipos_con_normas(familia):
        normas = list(tipo.normas.all())
        if normas:
            grupos.append({"tipo": tipo, "normas": normas})
    sin_tipo_qs = Norma.objects.filter(activa=True, tipo__isnull=True).select_related("familia").prefetch_related("perfiles")
    if familia:
        sin_tipo_qs = sin_tipo_qs.filter(familia=familia)
    sin_tipo = list(sin_tipo_qs)
    return grupos, sin_tipo


@requiere_permiso(Accion.CONSULTAR)
def biblioteca(request):
    familia = _familia_actual(request)
    grupos, sin_tipo = _agrupar_normas(familia)
    contexto = {
        "familia": familia,
        "familias": list(Familia.objects.order_by("id")),
        "grupos": grupos,
        "sin_tipo": sin_tipo,
        "q": request.GET.get("q", "").strip(),
        "total_normas": Norma.objects.filter(activa=True, familia=familia).count() if familia else 0,
    }
    return render(request, "catalogo/biblioteca.html", contexto)


@requiere_permiso(Accion.CONSULTAR)
def buscar(request):
    familia = _familia_actual(request)
    q = request.GET.get("q", "").strip()
    normas = Norma.objects.filter(activa=True).select_related("tipo", "familia").prefetch_related("perfiles")
    if familia:
        normas = normas.filter(familia=familia)
    if q:
        normas = normas.filter(Q(codigo__icontains=q) | Q(titulo__icontains=q) | Q(introduccion__icontains=q))
    else:
        normas = normas.none()
    return render(request, "catalogo/buscar.html", {"familia": familia, "q": q, "normas": list(normas)})


@requiere_permiso(Accion.CONSULTAR)
def guia(request):
    familia = _familia_actual(request)
    normas = list(
        Norma.objects.filter(activa=True, familia=familia)
        .select_related("tipo")
        .prefetch_related("perfiles")
        .order_by("tipo__orden", "codigo")
    ) if familia else []
    seleccionada_codigo = request.GET.get("norma")
    seleccionada = None
    if seleccionada_codigo:
        seleccionada = next((n for n in normas if n.codigo == seleccionada_codigo), None)
    if seleccionada is None and normas:
        seleccionada = normas[0]

    indice = []
    anterior = siguiente = None
    for i, norma in enumerate(normas):
        if seleccionada and norma.pk == seleccionada.pk:
            anterior = normas[i - 1] if i > 0 else None
            siguiente = normas[i + 1] if i + 1 < len(normas) else None
    # Agrupar índice por tipo.
    for tipo in _tipos_con_normas(familia):
        items = [n for n in normas if n.tipo_id == tipo.id]
        if items:
            indice.append({"tipo": tipo, "normas": items})
    sin_tipo = [n for n in normas if n.tipo_id is None]
    if sin_tipo:
        indice.append({"tipo": None, "normas": sin_tipo})

    return render(
        request,
        "catalogo/guia.html",
        {
            "familia": familia,
            "indice": indice,
            "seleccionada": seleccionada,
            "anterior": anterior,
            "siguiente": siguiente,
        },
    )


@requiere_permiso(Accion.CONSULTAR)
def ficha_norma(request, codigo):
    norma = get_object_or_404(
        Norma.objects.select_related("familia", "tipo").prefetch_related("perfiles", "normas_vinculadas"),
        codigo=codigo,
        activa=True,
    )
    apartados = list(
        Apartado.objects.filter(norma=norma, padre__isnull=True)
        .prefetch_related(Prefetch("hijos", queryset=Apartado.objects.order_by("orden", "codigo")))
        .order_by("orden", "codigo")
    )
    fuentes = [linea.strip() for linea in norma.fuentes.splitlines() if linea.strip()]
    perfiles = list(norma.perfiles.all())
    vinculadas = list(norma.normas_vinculadas.filter(activa=True))
    return render(
        request,
        "catalogo/ficha.html",
        {
            "norma": norma,
            "apartados": apartados,
            "fuentes": fuentes,
            "perfiles": perfiles,
            "vinculadas": vinculadas,
        },
    )


@requiere_permiso(Accion.CONSULTAR)
def mapa(request):
    familia = _familia_actual(request)
    grupos, sin_tipo = _agrupar_normas(familia)
    return render(request, "catalogo/mapa.html", {"familia": familia, "grupos": grupos, "sin_tipo": sin_tipo})
