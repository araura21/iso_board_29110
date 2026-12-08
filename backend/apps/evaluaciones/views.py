"""Vistas del tablero (HU-17), historial (HU-19), organizaciones (HU-11),
lista de verificación y marcado de ítems (HU-12, HU-13) y brechas (HU-18).

Capa de presentación: obtiene objetos, llama a los servicios y renderiza. No
calcula porcentajes ni estados.
"""
from django.contrib import messages
from django.core.exceptions import PermissionDenied
from django.http import FileResponse, Http404, HttpResponseBadRequest
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.decorators.http import require_POST

from apps.catalogo.models import Item, Norma
from apps.cuentas.decoradores import requiere_permiso
from apps.cuentas.permisos import Accion

from .forms import (
    DetalleRespuestaForm,
    EvidenciaArchivoForm,
    EvidenciaEnlaceForm,
    LIMITE_PERSONAS_VSE,
    ComparacionForm,
    NuevaEvaluacionForm,
    OrganizacionForm,
)
from .models import Evaluacion, Evidencia, Organizacion, Respuesta
from .servicios.captura import (
    EvaluacionCerradaError,
    ItemConRespuesta,
    ItemInvalidoError,
    ValorInvalidoError,
    arbol_con_respuestas,
    cerrar_evaluacion,
    crear_evaluacion,
    marcar_item,
    obtener_o_crear_evaluacion,
)
from .servicios.comparacion import comparar_evaluaciones, historial, serie_historial
from .servicios.dominio import Valor
from .servicios.evidencias import (
    EXTENSIONES_PERMITIDAS,
    ErrorDeEvidencia,
    TAMANO_MAXIMO_MB,
    adjuntar_evidencia_archivo,
    adjuntar_evidencia_enlace,
    eliminar_evidencia,
    guardar_detalle_respuesta,
    ruta_archivo_segura,
)
from .servicios.resultados import ResultadoEvaluacion, brechas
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


def _resolver_contexto_evaluacion(request, norma: Norma):
    """Determina qué evaluación u organización queda activa en la lista de verificación."""
    organizaciones = list(Organizacion.objects.select_related("perfil_objetivo").order_by("nombre"))
    evaluaciones_norma = list(
        Evaluacion.objects.filter(norma=norma).select_related("organizacion", "evaluador").order_by("-fecha", "-id")
    )
    puede_evaluar = request.user.puede(Accion.EVALUAR)
    evaluacion = None
    organizacion_activa = None

    evaluacion_param = request.GET.get("evaluacion", "").strip()
    organizacion_param = request.GET.get("organizacion", "").strip()

    if evaluacion_param:
        try:
            evaluacion_pk = int(evaluacion_param)
        except ValueError:
            raise Http404
        evaluacion = get_object_or_404(
            Evaluacion.objects.select_related("organizacion", "evaluador"), pk=evaluacion_pk, norma=norma
        )
        organizacion_activa = evaluacion.organizacion
    elif organizacion_param:
        try:
            organizacion_pk = int(organizacion_param)
        except ValueError:
            raise Http404
        organizacion_activa = get_object_or_404(Organizacion, pk=organizacion_pk)
        evaluacion = next(
            (e for e in evaluaciones_norma if e.organizacion_id == organizacion_activa.pk and not e.cerrada),
            None,
        )
    else:
        abierta = next((e for e in evaluaciones_norma if not e.cerrada), None)
        if abierta is not None:
            evaluacion = abierta
            organizacion_activa = abierta.organizacion
        elif puede_evaluar and organizaciones:
            organizacion_activa = organizaciones[0]
        elif evaluaciones_norma:
            evaluacion = evaluaciones_norma[0]
            organizacion_activa = evaluacion.organizacion

    puede_editar = puede_evaluar and (
        (evaluacion is not None and not evaluacion.cerrada) or (evaluacion is None and organizacion_activa is not None)
    )
    return {
        "organizaciones": organizaciones,
        "evaluaciones_norma": evaluaciones_norma,
        "evaluacion": evaluacion,
        "organizacion_activa": organizacion_activa,
        "puede_evaluar": puede_evaluar,
        "puede_editar": puede_editar,
    }


@requiere_permiso(Accion.CONSULTAR)
def lista_verificacion(request, norma_pk):
    norma = get_object_or_404(Norma.objects.select_related("familia"), pk=norma_pk)
    datos = _resolver_contexto_evaluacion(request, norma)
    evaluacion = datos["evaluacion"]
    arbol = arbol_con_respuestas(norma, evaluacion)
    indicador = ResultadoEvaluacion(evaluacion).indicador if evaluacion else None
    contexto = {
        **datos,
        "norma": norma,
        "arbol": arbol,
        "total_items": sum(n.total_items for n in arbol),
        "indicador": indicador,
        "valores": list(Valor),
    }
    return render(request, "evaluaciones/lista_verificacion.html", contexto)


@requiere_permiso(Accion.EVALUAR)
@require_POST
def marcar_item_vista(request, norma_pk, item_pk):
    """Marca o cambia el valor (C, P, NC, NA o vacío) de un ítem (HU-13, RF-07, RNF-01)."""
    norma = get_object_or_404(Norma, pk=norma_pk)
    item = get_object_or_404(Item.objects.select_related("apartado"), pk=item_pk, apartado__norma=norma, activo=True)

    evaluacion_param = request.POST.get("evaluacion", "").strip()
    organizacion_param = request.POST.get("organizacion", "").strip()
    if evaluacion_param:
        try:
            evaluacion_pk = int(evaluacion_param)
        except ValueError:
            raise Http404
        evaluacion = get_object_or_404(
            Evaluacion.objects.select_related("organizacion", "evaluador"), pk=evaluacion_pk, norma=norma
        )
    elif organizacion_param:
        try:
            organizacion_pk = int(organizacion_param)
        except ValueError:
            raise Http404
        organizacion = get_object_or_404(Organizacion, pk=organizacion_pk)
        evaluacion = obtener_o_crear_evaluacion(organizacion, norma, request.user)
    else:
        return HttpResponseBadRequest("Seleccione una organización o evaluación antes de marcar ítems.")

    valor = request.POST.get("valor", "")
    try:
        respuesta = marcar_item(evaluacion, item, valor)
    except EvaluacionCerradaError:
        raise PermissionDenied
    except (ItemInvalidoError, ValorInvalidoError) as error:
        return HttpResponseBadRequest(str(error))

    if request.headers.get("HX-Request") == "true":
        evidencias = list(respuesta.evidencias.all())
        contexto = {
            "norma": norma,
            "evaluacion": evaluacion,
            "organizacion_activa": evaluacion.organizacion,
            "entrada": ItemConRespuesta(item=item, respuesta=respuesta, evidencias=evidencias),
            "puede_editar": True,
            "puede_evaluar": True,
            "valores": list(Valor),
            "indicador": ResultadoEvaluacion(evaluacion).indicador,
            "oob_resumen": True,
        }
        return render(request, "evaluaciones/_fila_item_htmx.html", contexto)

    url = reverse("evaluaciones:lista_verificacion", args=[norma.pk])
    return redirect(f"{url}?evaluacion={evaluacion.pk}#item-{item.pk}")


@requiere_permiso(Accion.EVALUAR)
def crear_evaluacion_vista(request):
    """Crea una nueva evaluación para una organización y norma (HU-13, RF-14)."""
    inicial = {}
    if request.GET.get("organizacion"):
        inicial["organizacion"] = request.GET.get("organizacion")
    if request.GET.get("norma"):
        inicial["norma"] = request.GET.get("norma")

    form = NuevaEvaluacionForm(request.POST or None, initial=inicial)
    if request.method == "POST" and form.is_valid():
        evaluacion = crear_evaluacion(
            organizacion=form.cleaned_data["organizacion"],
            norma=form.cleaned_data["norma"],
            evaluador=request.user,
            fecha=form.cleaned_data["fecha"],
        )
        messages.success(
            request,
            f"Evaluación iniciada para «{evaluacion.organizacion.nombre}» en {evaluacion.norma.codigo}.",
        )
        url = reverse("evaluaciones:lista_verificacion", args=[evaluacion.norma.pk])
        return redirect(f"{url}?evaluacion={evaluacion.pk}")
    return render(request, "evaluaciones/evaluacion_form.html", {"form": form})


@requiere_permiso(Accion.EVALUAR)
@require_POST
def cerrar_evaluacion_vista(request, pk):
    """Cierra una evaluación para fijarla en el historial (RF-14)."""
    evaluacion = get_object_or_404(Evaluacion.objects.select_related("organizacion", "norma"), pk=pk)
    cerrar_evaluacion(evaluacion)
    messages.success(request, f"Evaluación de {evaluacion.norma.codigo} cerrada; ya no admite cambios.")
    destino = request.POST.get("siguiente")
    if destino == "detalle":
        return redirect("evaluaciones:detalle_evaluacion", evaluacion.pk)
    url = reverse("evaluaciones:lista_verificacion", args=[evaluacion.norma.pk])
    return redirect(f"{url}?evaluacion={evaluacion.pk}")


@requiere_permiso(Accion.EVALUAR)
@require_POST
def abrir_item_evidencias(request, norma_pk, item_pk):
    """Obtiene o crea por POST la evaluación abierta de la organización para abrir los detalles del ítem (HU-14)."""
    norma = get_object_or_404(Norma, pk=norma_pk)
    item = get_object_or_404(Item, pk=item_pk, apartado__norma=norma, activo=True)
    organizacion_param = request.POST.get("organizacion", "").strip()
    if organizacion_param:
        try:
            organizacion_pk = int(organizacion_param)
        except ValueError:
            raise Http404
        organizacion = get_object_or_404(Organizacion, pk=organizacion_pk)
    else:
        organizacion = Organizacion.objects.order_by("nombre").first()
        if organizacion is None:
            messages.warning(request, "Registre primero una organización para adjuntar evidencias.")
            return redirect("evaluaciones:registrar_organizacion")
    evaluacion = obtener_o_crear_evaluacion(organizacion, norma, request.user)
    return redirect("evaluaciones:item_evidencias", evaluacion_pk=evaluacion.pk, item_pk=item.pk)


@requiere_permiso(Accion.CONSULTAR)
def item_evidencias(request, evaluacion_pk, item_pk):
    """Observación, responsable, fecha y evidencias (archivos y enlaces) de un ítem (HU-14, RF-08)."""
    evaluacion = get_object_or_404(
        Evaluacion.objects.select_related("organizacion", "norma", "evaluador"), pk=evaluacion_pk
    )
    item = get_object_or_404(Item.objects.select_related("apartado"), pk=item_pk, apartado__norma=evaluacion.norma)
    respuesta = Respuesta.objects.filter(evaluacion=evaluacion, item=item).prefetch_related("evidencias").first()
    puede_editar = request.user.puede(Accion.EVALUAR) and not evaluacion.cerrada

    detalle_inicial = (
        {
            "observacion": respuesta.observacion,
            "responsable": respuesta.responsable,
            "fecha": respuesta.fecha,
        }
        if respuesta
        else {}
    )
    detalle_form = DetalleRespuestaForm(initial=detalle_inicial)
    enlace_form = EvidenciaEnlaceForm()
    archivo_form = EvidenciaArchivoForm()

    if request.method == "POST":
        if not puede_editar:
            raise PermissionDenied
        accion = request.POST.get("accion", "")
        if accion == "detalle":
            detalle_form = DetalleRespuestaForm(request.POST)
            if detalle_form.is_valid():
                try:
                    guardar_detalle_respuesta(
                        evaluacion=evaluacion,
                        item=item,
                        observacion=detalle_form.cleaned_data["observacion"],
                        responsable=detalle_form.cleaned_data["responsable"],
                        fecha=detalle_form.cleaned_data["fecha"],
                    )
                except EvaluacionCerradaError:
                    raise PermissionDenied
                messages.success(request, f"Observación y metadatos de {item.codigo} guardados.")
                return redirect("evaluaciones:item_evidencias", evaluacion_pk=evaluacion.pk, item_pk=item.pk)
        elif accion == "enlace":
            enlace_form = EvidenciaEnlaceForm(request.POST)
            if enlace_form.is_valid():
                try:
                    adjuntar_evidencia_enlace(
                        evaluacion=evaluacion,
                        item=item,
                        url=enlace_form.cleaned_data["url"],
                        descripcion=enlace_form.cleaned_data["descripcion"],
                    )
                except EvaluacionCerradaError:
                    raise PermissionDenied
                except ErrorDeEvidencia as error:
                    enlace_form.add_error("url", str(error))
                else:
                    messages.success(request, f"Enlace de evidencia adjuntado a {item.codigo}.")
                    return redirect("evaluaciones:item_evidencias", evaluacion_pk=evaluacion.pk, item_pk=item.pk)
        elif accion == "archivo":
            archivo_form = EvidenciaArchivoForm(request.POST, request.FILES)
            if archivo_form.is_valid():
                try:
                    adjuntar_evidencia_archivo(
                        evaluacion=evaluacion,
                        item=item,
                        archivo=archivo_form.cleaned_data["archivo"],
                        descripcion=archivo_form.cleaned_data["descripcion"],
                    )
                except EvaluacionCerradaError:
                    raise PermissionDenied
                except ErrorDeEvidencia as error:
                    archivo_form.add_error("archivo", str(error))
                else:
                    messages.success(request, f"Archivo de evidencia adjuntado a {item.codigo}.")
                    return redirect("evaluaciones:item_evidencias", evaluacion_pk=evaluacion.pk, item_pk=item.pk)
        else:
            return HttpResponseBadRequest("Acción no reconocida.")

    evidencias = list(respuesta.evidencias.all()) if respuesta else []
    contexto = {
        "evaluacion": evaluacion,
        "item": item,
        "respuesta": respuesta,
        "evidencias": evidencias,
        "puede_editar": puede_editar,
        "detalle_form": detalle_form,
        "enlace_form": enlace_form,
        "archivo_form": archivo_form,
        "indicador": ResultadoEvaluacion(evaluacion).indicador,
        "extensiones_permitidas": ", ".join(sorted(EXTENSIONES_PERMITIDAS)),
        "tamano_maximo_mb": TAMANO_MAXIMO_MB,
    }
    return render(request, "evaluaciones/item_evidencias.html", contexto)


@requiere_permiso(Accion.EVALUAR)
@require_POST
def eliminar_evidencia_vista(request, pk):
    """Elimina una evidencia adjunta de una evaluación abierta (HU-14)."""
    evidencia = get_object_or_404(
        Evidencia.objects.select_related("respuesta__evaluacion", "respuesta__item"), pk=pk
    )
    evaluacion_pk = evidencia.respuesta.evaluacion_id
    item_pk = evidencia.respuesta.item_id
    try:
        eliminar_evidencia(evidencia)
    except EvaluacionCerradaError:
        raise PermissionDenied
    messages.success(request, "Evidencia eliminada.")
    return redirect("evaluaciones:item_evidencias", evaluacion_pk=evaluacion_pk, item_pk=item_pk)


@requiere_permiso(Accion.CONSULTAR)
def descargar_evidencia(request, pk):
    """Descarga un archivo de evidencia verificando permisos y ruta segura dentro de MEDIA_ROOT."""
    evidencia = get_object_or_404(Evidencia, pk=pk, tipo=Evidencia.Tipo.ARCHIVO)
    ruta = ruta_archivo_segura(evidencia.ruta)
    if ruta is None or not ruta.is_file():
        raise Http404("El archivo de evidencia no se encuentra disponible.")
    return FileResponse(ruta.open("rb"), as_attachment=True, filename=ruta.name)


@requiere_permiso(Accion.CONSULTAR)
def tablero_organizacion(request, pk):
    organizacion = get_object_or_404(Organizacion.objects.select_related("perfil_objetivo"), pk=pk)
    contexto = {
        "resumen": resumen_organizacion(organizacion),
        "puede_evaluar": request.user.puede(Accion.EVALUAR),
    }
    return render(request, "evaluaciones/tablero_organizacion.html", contexto)


@requiere_permiso(Accion.CONSULTAR)
def detalle(request, pk):
    evaluacion = get_object_or_404(Evaluacion.objects.select_related("organizacion", "norma", "evaluador"), pk=pk)
    contexto = {
        "detalle": detalle_evaluacion(evaluacion),
        "puede_evaluar": request.user.puede(Accion.EVALUAR),
    }
    return render(request, "evaluaciones/detalle_evaluacion.html", contexto)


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
