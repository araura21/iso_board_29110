"""Indicador de cumplimiento: conteo, porcentaje y estado juntos.

Es el objeto que consumen el tablero, el historial y los reportes, para que
ninguno de ellos repita la fórmula ni las reglas de estado.
"""
from dataclasses import dataclass
from decimal import Decimal

from .calculo import Conteo, calcular_cumplimiento, formatear_porcentaje
from .dominio import Estado
from .estado import determinar_estado


@dataclass(frozen=True)
class Indicador:
    conteo: Conteo
    porcentaje: Decimal | None
    estado: Estado

    @property
    def porcentaje_texto(self) -> str:
        return formatear_porcentaje(self.porcentaje)

    @property
    def porcentaje_grafico(self) -> float | None:
        """Valor numérico para Chart.js; None se dibuja como hueco."""
        return None if self.porcentaje is None else float(self.porcentaje)


def construir_indicador(conteo: Conteo, evidencias_completas: bool = True) -> Indicador:
    return Indicador(
        conteo=conteo,
        porcentaje=calcular_cumplimiento(conteo),
        estado=determinar_estado(conteo, evidencias_completas),
    )
