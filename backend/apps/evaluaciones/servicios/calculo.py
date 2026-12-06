"""Porcentaje de cumplimiento (RN-01, HU-15).

    Cumplimiento (%) = (C + 0,5 × P) / (T − NA) × 100

Los ítems sin respuesta cuentan en T y no suman. Se usa Decimal para que los
valores límite (39,75 %, 99,75 %) sean exactos y se comparen sin redondear.
"""
from collections import Counter
from dataclasses import dataclass, fields
from decimal import ROUND_DOWN, Decimal
from typing import Iterable

from .dominio import Valor

CIEN = Decimal("100")
TEXTO_SIN_APLICABLES = "Sin ítems aplicables"


@dataclass(frozen=True)
class Conteo:
    """Cantidad de ítems por valor de respuesta. Es sumable para agregar procesos u organizaciones."""

    cumple: int = 0
    parcial: int = 0
    no_cumple: int = 0
    no_aplica: int = 0
    sin_respuesta: int = 0

    @property
    def total(self) -> int:
        """T: todos los ítems, respondidos o no."""
        return sum(getattr(self, campo.name) for campo in fields(self))

    @property
    def aplicables(self) -> int:
        """T − NA: denominador de la fórmula."""
        return self.total - self.no_aplica

    @property
    def respondidos(self) -> int:
        return self.total - self.sin_respuesta

    @property
    def brechas(self) -> int:
        return self.no_cumple + self.parcial

    def cantidad(self, valor: Valor | None) -> int:
        return getattr(self, _CAMPO_POR_VALOR[valor])

    def __add__(self, otro: "Conteo") -> "Conteo":
        return Conteo(*(getattr(self, c.name) + getattr(otro, c.name) for c in fields(self)))


_CAMPO_POR_VALOR = {
    Valor.CUMPLE: "cumple",
    Valor.PARCIAL: "parcial",
    Valor.NO_CUMPLE: "no_cumple",
    Valor.NO_APLICA: "no_aplica",
    None: "sin_respuesta",
}

# Orden de presentación de los valores (incluye "sin respuesta" como None).
VALORES_CON_VACIO: tuple[Valor | None, ...] = (*Valor, None)


def contar(valores: Iterable["str | Valor | None"]) -> Conteo:
    """Cuenta una secuencia de valores de respuesta; '' o None significa sin respuesta."""
    frecuencias = Counter(Valor.desde(v) for v in valores)
    return Conteo(**{_CAMPO_POR_VALOR[valor]: n for valor, n in frecuencias.items()})


def sumar(conteos: Iterable[Conteo]) -> Conteo:
    return sum(conteos, start=Conteo())


def calcular_cumplimiento(conteo: Conteo) -> Decimal | None:
    """Devuelve el porcentaje exacto, o None si no hay ítems aplicables (T − NA = 0)."""
    if conteo.aplicables == 0:
        return None
    puntos = sum(
        (conteo.cantidad(valor) * valor.peso for valor in Valor if valor.peso is not None),
        start=Decimal(0),
    )
    return puntos / conteo.aplicables * CIEN


def formatear_porcentaje(porcentaje: Decimal | None) -> str:
    """Texto para mostrar: un decimal truncado y coma decimal (39,75 → '39,7 %')."""
    if porcentaje is None:
        return TEXTO_SIN_APLICABLES
    truncado = Decimal(porcentaje).quantize(Decimal("0.1"), rounding=ROUND_DOWN)
    return f"{truncado} %".replace(".", ",")
