"""Vocabulario del dominio de evaluación: valores de respuesta y estados (RN-01, RN-02)."""
from decimal import Decimal
from enum import Enum


class Valor(str, Enum):
    """Valor que un evaluador asigna a un ítem de verificación (RF-07)."""

    CUMPLE = "C"
    PARCIAL = "P"
    NO_CUMPLE = "NC"
    NO_APLICA = "NA"

    @property
    def etiqueta(self) -> str:
        return _ETIQUETAS_VALOR[self]

    @property
    def peso(self) -> Decimal | None:
        """Aporte del valor al cumplimiento. NA no tiene peso porque se excluye del cálculo."""
        return _PESOS[self]

    @property
    def es_brecha(self) -> bool:
        """RN-03: una brecha es un ítem NC o P."""
        return self in (Valor.NO_CUMPLE, Valor.PARCIAL)

    @classmethod
    def desde(cls, valor: "str | Valor | None") -> "Valor | None":
        """Convierte lo guardado en la base ('' o None = sin respuesta) en un Valor."""
        return cls(valor) if valor else None


_ETIQUETAS_VALOR = {
    Valor.CUMPLE: "Cumple",
    Valor.PARCIAL: "Cumple parcialmente",
    Valor.NO_CUMPLE: "No cumple",
    Valor.NO_APLICA: "No aplica",
}

_PESOS = {
    Valor.CUMPLE: Decimal("1"),
    Valor.PARCIAL: Decimal("0.5"),
    Valor.NO_CUMPLE: Decimal("0"),
    Valor.NO_APLICA: None,
}

ETIQUETA_SIN_RESPUESTA = "Sin respuesta"


def etiqueta_valor(valor: "Valor | None") -> str:
    return valor.etiqueta if valor else ETIQUETA_SIN_RESPUESTA


class Estado(str, Enum):
    """Estado de aplicación de una norma (RN-02 y sus casos límite)."""

    NO_INICIADO = "no_iniciado"
    EN_INICIO = "en_inicio"
    EN_PROGRESO = "en_progreso"
    CASI_CONFORME = "casi_conforme"
    CONFORME = "conforme"
    SIN_APLICABLES = "sin_aplicables"

    @property
    def etiqueta(self) -> str:
        return _ETIQUETAS_ESTADO[self]


_ETIQUETAS_ESTADO = {
    Estado.NO_INICIADO: "No iniciado",
    Estado.EN_INICIO: "En inicio",
    Estado.EN_PROGRESO: "En progreso",
    Estado.CASI_CONFORME: "Casi conforme",
    Estado.CONFORME: "Conforme",
    Estado.SIN_APLICABLES: "Sin ítems aplicables",
}
