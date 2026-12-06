"""Comparación de dos evaluaciones en el tiempo (RF-14, HU-19). Módulo puro."""
from dataclasses import dataclass
from decimal import Decimal
from enum import Enum
from typing import Mapping

from .dominio import Valor
from .indicadores import Indicador


class Tendencia(str, Enum):
    MEJORA = "mejora"
    RETROCESO = "retroceso"
    CAMBIO = "cambio"  # el valor cambió sin variar el puntaje, o pasa a o desde NA

    @property
    def etiqueta(self) -> str:
        return self.value.capitalize()


@dataclass(frozen=True)
class CambioItem:
    codigo: str
    antes: Valor | None
    despues: Valor | None
    tendencia: Tendencia


@dataclass(frozen=True)
class Comparacion:
    anterior: Indicador
    posterior: Indicador
    cambios: list[CambioItem]

    @property
    def diferencia_puntos(self) -> Decimal | None:
        """Variación del porcentaje en puntos; None si alguna no tiene ítems aplicables."""
        if self.anterior.porcentaje is None or self.posterior.porcentaje is None:
            return None
        return self.posterior.porcentaje - self.anterior.porcentaje

    def cantidad(self, tendencia: Tendencia) -> int:
        return sum(1 for cambio in self.cambios if cambio.tendencia is tendencia)


def _puntaje(valor: Valor | None) -> Decimal | None:
    """Sin respuesta puntúa como NC (cuenta en T y no suma); NA no tiene puntaje."""
    return Decimal(0) if valor is None else valor.peso


def _tendencia(antes: Valor | None, despues: Valor | None) -> Tendencia:
    puntaje_antes, puntaje_despues = _puntaje(antes), _puntaje(despues)
    if puntaje_antes is None or puntaje_despues is None or puntaje_antes == puntaje_despues:
        return Tendencia.CAMBIO
    return Tendencia.MEJORA if puntaje_despues > puntaje_antes else Tendencia.RETROCESO


def comparar_respuestas(
    antes: Mapping[str, "str | Valor | None"], despues: Mapping[str, "str | Valor | None"]
) -> list[CambioItem]:
    """Lista los ítems (por código) cuyo valor cambió entre dos evaluaciones, ordenados por código."""
    cambios = []
    for codigo in sorted(set(antes) | set(despues)):
        valor_antes, valor_despues = Valor.desde(antes.get(codigo)), Valor.desde(despues.get(codigo))
        if valor_antes != valor_despues:
            cambios.append(CambioItem(codigo, valor_antes, valor_despues, _tendencia(valor_antes, valor_despues)))
    return cambios


def comparar(
    anterior: Indicador,
    posterior: Indicador,
    respuestas_anteriores: Mapping[str, "str | Valor | None"],
    respuestas_posteriores: Mapping[str, "str | Valor | None"],
) -> Comparacion:
    return Comparacion(anterior, posterior, comparar_respuestas(respuestas_anteriores, respuestas_posteriores))
