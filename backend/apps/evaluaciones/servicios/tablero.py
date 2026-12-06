"""Datos del tablero de estado (RF-11, HU-17).

Arma resúmenes listos para mostrar o exportar. No conoce HTML: las series de
los gráficos son listas simples que la plantilla entrega a Chart.js.
"""
from dataclasses import dataclass, field

from ..models import Evaluacion, Organizacion
from .calculo import VALORES_CON_VACIO
from .dominio import etiqueta_valor
from .indicadores import Indicador
from .resultados import (
    ItemEvaluado,
    ResultadoApartado,
    ResultadoEvaluacion,
    indicador_conjunto,
    ultimas_evaluaciones,
)


@dataclass(frozen=True)
class SerieGrafico:
    etiquetas: list[str]
    valores: list[float | int | None]

    def como_dict(self) -> dict:
        return {"etiquetas": self.etiquetas, "valores": self.valores}


def serie_porcentajes(pares: list[tuple[str, Indicador]]) -> SerieGrafico:
    return SerieGrafico([etiqueta for etiqueta, _ in pares], [ind.porcentaje_grafico for _, ind in pares])


def serie_respuestas(indicador: Indicador) -> SerieGrafico:
    """Distribución de respuestas (C, P, NC, NA y sin respuesta)."""
    return SerieGrafico(
        [etiqueta_valor(valor) for valor in VALORES_CON_VACIO],
        [indicador.conteo.cantidad(valor) for valor in VALORES_CON_VACIO],
    )


@dataclass(frozen=True)
class FilaNorma:
    resultado: ResultadoEvaluacion

    @property
    def evaluacion(self) -> Evaluacion:
        return self.resultado.evaluacion

    @property
    def indicador(self) -> Indicador:
        return self.resultado.indicador


@dataclass(frozen=True)
class ResumenOrganizacion:
    organizacion: Organizacion
    indicador: Indicador
    filas: list[FilaNorma] = field(default_factory=list)

    @property
    def grafico_normas(self) -> SerieGrafico:
        return serie_porcentajes([(f.evaluacion.norma.codigo, f.indicador) for f in self.filas])

    @property
    def grafico_respuestas(self) -> SerieGrafico:
        return serie_respuestas(self.indicador)


def resumen_organizacion(organizacion: Organizacion) -> ResumenOrganizacion:
    resultados = [ResultadoEvaluacion(e) for e in ultimas_evaluaciones(organizacion)]
    return ResumenOrganizacion(
        organizacion=organizacion,
        indicador=indicador_conjunto(resultados),
        filas=[FilaNorma(r) for r in resultados],
    )


def resumenes_organizaciones() -> list[ResumenOrganizacion]:
    return [resumen_organizacion(o) for o in Organizacion.objects.select_related("perfil_objetivo")]


@dataclass(frozen=True)
class DetalleEvaluacion:
    evaluacion: Evaluacion
    indicador: Indicador
    apartados: list[ResultadoApartado]
    items_sin_evidencia: list[ItemEvaluado]

    @property
    def grafico_apartados(self) -> SerieGrafico:
        return serie_porcentajes([(r.apartado.codigo, r.indicador) for r in self.apartados])

    @property
    def grafico_respuestas(self) -> SerieGrafico:
        return serie_respuestas(self.indicador)


def detalle_evaluacion(evaluacion: Evaluacion) -> DetalleEvaluacion:
    resultado = ResultadoEvaluacion(evaluacion)
    return DetalleEvaluacion(
        evaluacion=evaluacion,
        indicador=resultado.indicador,
        apartados=resultado.por_apartado_raiz(),
        items_sin_evidencia=resultado.items_sin_evidencia(),
    )
