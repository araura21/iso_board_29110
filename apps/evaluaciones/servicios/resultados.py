"""Resultados de cumplimiento a partir de la base de datos (RF-09, RF-10).

Este módulo solo reúne los datos (ítems, respuestas y evidencias) y delega la
fórmula y el estado en los módulos puros. Agregados:

- por apartado raíz (proceso): RN-01 sobre los ítems de ese apartado y sus hijos;
- por organización: RN-01 sobre la suma de ítems de la última evaluación de cada norma.
"""
from dataclasses import dataclass
from decimal import ROUND_DOWN, Decimal
from functools import cached_property
from typing import Iterable

from django.db.models import Count, Q

from apps.catalogo.models import Apartado, Item

from ..models import Evaluacion, Organizacion, Respuesta
from .calculo import contar
from .dominio import Valor
from .indicadores import Indicador, construir_indicador


@dataclass(frozen=True)
class ItemEvaluado:
    """Un ítem de la norma con la respuesta que recibió en una evaluación."""

    item_id: int
    codigo: str
    enunciado: str
    apartado_raiz_id: int
    valor: Valor | None
    tiene_evidencia: bool

    @property
    def falta_evidencia(self) -> bool:
        """Para declarar Conforme, cada ítem C necesita al menos una evidencia (RN-02)."""
        return self.valor is Valor.CUMPLE and not self.tiene_evidencia


@dataclass(frozen=True)
class ResultadoApartado:
    apartado: Apartado
    indicador: Indicador


def indicador_de(items: Iterable[ItemEvaluado]) -> Indicador:
    """Único punto donde un conjunto de ítems evaluados se convierte en indicador."""
    items = list(items)
    return construir_indicador(
        contar(item.valor for item in items),
        evidencias_completas=not any(item.falta_evidencia for item in items),
    )


class ResultadoEvaluacion:
    """Carga una sola vez los ítems de una evaluación y calcula sus indicadores."""

    def __init__(self, evaluacion: Evaluacion):
        self.evaluacion = evaluacion

    @cached_property
    def items(self) -> list[ItemEvaluado]:
        respuestas = {
            item_id: (valor, evidencias)
            for item_id, valor, evidencias in Respuesta.objects.filter(evaluacion=self.evaluacion)
            .annotate(n_evidencias=Count("evidencias"))
            .values_list("item_id", "valor", "n_evidencias")
        }
        # Ítems activos de la norma más los inactivos que ya tienen respuesta (historial).
        items = (
            Item.objects.filter(apartado__norma_id=self.evaluacion.norma_id)
            .filter(Q(activo=True) | Q(id__in=respuestas.keys()))
            .order_by("apartado__orden", "orden", "codigo")
            .values_list("id", "codigo", "enunciado", "apartado_id")
        )
        raiz = self._raices()
        resultado = []
        for item_id, codigo, enunciado, apartado_id in items:
            valor, evidencias = respuestas.get(item_id, ("", 0))
            resultado.append(
                ItemEvaluado(item_id, codigo, enunciado, raiz[apartado_id], Valor.desde(valor), evidencias > 0)
            )
        return resultado

    def _raices(self) -> dict[int, int]:
        """Mapa apartado → apartado raíz, recorriendo `padre` sin suponer niveles fijos."""
        padres = dict(Apartado.objects.filter(norma_id=self.evaluacion.norma_id).values_list("id", "padre_id"))
        raices: dict[int, int] = {}
        for apartado_id in padres:
            actual = apartado_id
            while padres.get(actual) is not None:
                actual = padres[actual]
            raices[apartado_id] = actual
        return raices

    @cached_property
    def indicador(self) -> Indicador:
        return indicador_de(self.items)

    def por_apartado_raiz(self) -> list[ResultadoApartado]:
        raices = Apartado.objects.filter(norma_id=self.evaluacion.norma_id, padre__isnull=True)
        return [
            ResultadoApartado(apartado, indicador_de(i for i in self.items if i.apartado_raiz_id == apartado.id))
            for apartado in raices
        ]

    def items_sin_evidencia(self) -> list[ItemEvaluado]:
        return [item for item in self.items if item.falta_evidencia]

    def respuestas_por_codigo(self) -> dict[str, Valor | None]:
        return {item.codigo: item.valor for item in self.items}


def ultimas_evaluaciones(organizacion: Organizacion) -> list[Evaluacion]:
    """La evaluación más reciente de cada norma evaluada en la organización."""
    ultimas: dict[int, Evaluacion] = {}
    for evaluacion in organizacion.evaluaciones.select_related("norma", "evaluador").order_by("-fecha", "-id"):
        ultimas.setdefault(evaluacion.norma_id, evaluacion)
    return sorted(ultimas.values(), key=lambda e: e.norma.codigo)


def indicador_conjunto(resultados: Iterable[ResultadoEvaluacion]) -> Indicador:
    return indicador_de(item for resultado in resultados for item in resultado.items)


VALORES_BRECHA = [valor.value for valor in Valor if valor.es_brecha]


def brechas(evaluacion: Evaluacion):
    """Respuestas NC o P de una evaluación (RN-03), con su ítem, ordenadas por código."""
    return (
        Respuesta.objects.filter(evaluacion=evaluacion, valor__in=VALORES_BRECHA)
        .select_related("item")
        .order_by("item__codigo")
    )


def recalcular_evaluacion(evaluacion: Evaluacion) -> Indicador:
    """Actualiza la copia de porcentaje y estado guardada en la evaluación."""
    indicador = ResultadoEvaluacion(evaluacion).indicador
    porcentaje = None
    if indicador.porcentaje is not None:
        porcentaje = indicador.porcentaje.quantize(Decimal("0.0001"), rounding=ROUND_DOWN)
    Evaluacion.objects.filter(pk=evaluacion.pk).update(porcentaje=porcentaje, estado=indicador.estado.value)
    return indicador
