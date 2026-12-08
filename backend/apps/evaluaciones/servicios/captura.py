"""Captura de evaluaciones y marcado de ítems de verificación (HU-13, RF-07, RNF-01).

Capa de negocio: encapsula la creación y cierre de evaluaciones, el marcado de
respuestas (C, P, NC, NA) y el armado del árbol de verificación con sus respuestas
y evidencias sin consultas N+1. El recálculo de porcentaje y estado ocurre por
señales (`signals.py`) usando los módulos puros `calculo.py` y `estado.py`.
"""
from dataclasses import dataclass, field
import datetime

from django.utils import timezone

from apps.catalogo.models import Apartado, Item, Norma
from apps.catalogo.servicios.lista import NodoLista, arbol_lista

from ..models import Evaluacion, Evidencia, Organizacion, Respuesta
from .dominio import Valor


class EvaluacionCerradaError(Exception):
    """Se intentó modificar una evaluación cerrada (RF-14)."""


class ItemInvalidoError(Exception):
    """El ítem no pertenece a la norma evaluada o no está activo."""


class ValorInvalidoError(Exception):
    """El valor indicado no es uno de los cuatro permitidos ni vacío."""


@dataclass
class ItemConRespuesta:
    """Un ítem de la lista junto con su respuesta y evidencias en la evaluación activa."""

    item: Item
    respuesta: Respuesta | None = None
    evidencias: list[Evidencia] = field(default_factory=list)

    @property
    def valor(self) -> str:
        return self.respuesta.valor if self.respuesta else ""

    @property
    def valor_etiqueta(self) -> str:
        return self.respuesta.get_valor_display() if self.respuesta and self.respuesta.valor else "Sin respuesta"


@dataclass
class NodoConRespuestas:
    """Espejo de `NodoLista` que envuelve cada ítem con su respuesta de la evaluación."""

    apartado: Apartado
    items: list[ItemConRespuesta] = field(default_factory=list)
    hijos: list["NodoConRespuestas"] = field(default_factory=list)

    @property
    def total_items(self) -> int:
        return len(self.items) + sum(hijo.total_items for hijo in self.hijos)


def _envolver_nodos(nodos: list[NodoLista], mapa_respuestas: dict[int, Respuesta]) -> list[NodoConRespuestas]:
    resultado = []
    for nodo in nodos:
        items_envueltos = []
        for item in nodo.items:
            respuesta = mapa_respuestas.get(item.id)
            evidencias = list(respuesta.evidencias.all()) if respuesta else []
            items_envueltos.append(ItemConRespuesta(item=item, respuesta=respuesta, evidencias=evidencias))
        resultado.append(
            NodoConRespuestas(
                apartado=nodo.apartado,
                items=items_envueltos,
                hijos=_envolver_nodos(nodo.hijos, mapa_respuestas),
            )
        )
    return resultado


def arbol_con_respuestas(norma: Norma, evaluacion: Evaluacion | None = None) -> list[NodoConRespuestas]:
    """Devuelve el árbol de apartados de `norma` con respuestas y evidencias si hay evaluación."""
    nodos = arbol_lista(norma)
    mapa_respuestas: dict[int, Respuesta] = {}
    if evaluacion is not None:
        respuestas = Respuesta.objects.filter(evaluacion=evaluacion).prefetch_related("evidencias")
        mapa_respuestas = {r.item_id: r for r in respuestas}
    return _envolver_nodos(nodos, mapa_respuestas)


def obtener_o_crear_evaluacion(organizacion: Organizacion, norma: Norma, evaluador) -> Evaluacion:
    """Devuelve la evaluación abierta más reciente para la organización y norma, o crea una nueva."""
    abierta = (
        Evaluacion.objects.filter(organizacion=organizacion, norma=norma, cerrada=False)
        .select_related("organizacion", "norma", "evaluador")
        .order_by("-fecha", "-id")
        .first()
    )
    if abierta is not None:
        return abierta
    return crear_evaluacion(organizacion=organizacion, norma=norma, evaluador=evaluador)


def crear_evaluacion(
    organizacion: Organizacion,
    norma: Norma,
    evaluador,
    fecha: datetime.date | None = None,
) -> Evaluacion:
    """Crea una evaluación abierta nueva (permite múltiples evaluaciones en el historial, RF-14)."""
    return Evaluacion.objects.create(
        organizacion=organizacion,
        norma=norma,
        evaluador=evaluador,
        fecha=fecha or timezone.localdate(),
    )


def cerrar_evaluacion(evaluacion: Evaluacion) -> Evaluacion:
    """Marca la evaluación como cerrada para congelarla en el historial."""
    if not evaluacion.cerrada:
        evaluacion.cerrada = True
        evaluacion.save(update_fields=["cerrada"])
    return evaluacion


def validar_valor(valor: str) -> str:
    """Valida que el valor sea '', 'C', 'P', 'NC' o 'NA'."""
    limpio = (valor or "").strip().upper()
    if limpio == "":
        return ""
    try:
        return Valor(limpio).value
    except ValueError as error:
        raise ValorInvalidoError(f"Valor de respuesta no válido: {valor}") from error


def marcar_item(evaluacion: Evaluacion, item: Item, valor: str) -> Respuesta:
    """Guarda o actualiza el valor de un ítem en una evaluación abierta (RF-07)."""
    if evaluacion.cerrada:
        raise EvaluacionCerradaError("La evaluación está cerrada y no admite cambios.")
    if item.apartado.norma_id != evaluacion.norma_id:
        raise ItemInvalidoError("El ítem no pertenece a la norma de esta evaluación.")
    valor_valido = validar_valor(valor)
    respuesta, _ = Respuesta.objects.update_or_create(
        evaluacion=evaluacion,
        item=item,
        defaults={"valor": valor_valido},
    )
    return respuesta
