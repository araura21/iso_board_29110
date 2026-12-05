"""Historial y comparación de evaluaciones desde la base de datos (RF-14, HU-19)."""
from dataclasses import dataclass

from apps.catalogo.models import Norma

from ..models import Evaluacion, Organizacion
from .dominio import etiqueta_valor
from .historial import Comparacion, Tendencia, comparar
from .indicadores import Indicador
from .resultados import ResultadoEvaluacion
from .tablero import SerieGrafico, serie_porcentajes


class EvaluacionesNoComparables(ValueError):
    """Solo se comparan dos evaluaciones distintas de la misma norma y organización."""


@dataclass(frozen=True)
class PuntoHistorial:
    evaluacion: Evaluacion
    indicador: Indicador


@dataclass(frozen=True)
class FilaCambio:
    codigo: str
    enunciado: str
    antes: str
    despues: str
    tendencia: Tendencia


@dataclass(frozen=True)
class ResultadoComparacion:
    anterior: Evaluacion
    posterior: Evaluacion
    comparacion: Comparacion
    filas: list[FilaCambio]

    @property
    def mejoras(self) -> int:
        return self.comparacion.cantidad(Tendencia.MEJORA)

    @property
    def retrocesos(self) -> int:
        return self.comparacion.cantidad(Tendencia.RETROCESO)


def historial(organizacion: Organizacion, norma: Norma) -> list[PuntoHistorial]:
    """Evaluaciones de una norma en una organización, de la más antigua a la más reciente."""
    evaluaciones = (
        Evaluacion.objects.filter(organizacion=organizacion, norma=norma)
        .select_related("evaluador")
        .order_by("fecha", "id")
    )
    return [PuntoHistorial(e, ResultadoEvaluacion(e).indicador) for e in evaluaciones]


def serie_historial(puntos: list[PuntoHistorial]) -> SerieGrafico:
    return serie_porcentajes([(p.evaluacion.fecha.isoformat(), p.indicador) for p in puntos])


def comparar_evaluaciones(una: Evaluacion, otra: Evaluacion) -> ResultadoComparacion:
    if una.pk == otra.pk:
        raise EvaluacionesNoComparables("Seleccione dos evaluaciones distintas.")
    if (una.organizacion_id, una.norma_id) != (otra.organizacion_id, otra.norma_id):
        raise EvaluacionesNoComparables("Las evaluaciones deben ser de la misma norma y organización.")

    anterior, posterior = sorted((una, otra), key=lambda e: (e.fecha, e.pk))
    resultado_anterior, resultado_posterior = ResultadoEvaluacion(anterior), ResultadoEvaluacion(posterior)
    comparacion = comparar(
        resultado_anterior.indicador,
        resultado_posterior.indicador,
        resultado_anterior.respuestas_por_codigo(),
        resultado_posterior.respuestas_por_codigo(),
    )
    enunciados = {i.codigo: i.enunciado for i in resultado_anterior.items + resultado_posterior.items}
    filas = [
        FilaCambio(c.codigo, enunciados.get(c.codigo, ""), etiqueta_valor(c.antes), etiqueta_valor(c.despues), c.tendencia)
        for c in comparacion.cambios
    ]
    return ResultadoComparacion(anterior, posterior, comparacion, filas)
