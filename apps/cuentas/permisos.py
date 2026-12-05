"""Matriz de permisos por rol (RN-04).

Módulo puro: no depende de Django ni de la base de datos. La matriz es la única
fuente de verdad sobre qué puede hacer cada rol; vistas y plantillas la consultan
a través de `puede`, nunca comparan roles directamente.
"""
from enum import Enum


class Rol(str, Enum):
    ADMINISTRADOR = "administrador"
    EVALUADOR = "evaluador"
    CONSULTOR = "consultor"

    @property
    def etiqueta(self) -> str:
        return self.value.capitalize()


class Accion(str, Enum):
    CONSULTAR = "consultar"      # biblioteca, fichas y tablero
    EVALUAR = "evaluar"          # registrar organizaciones y evaluaciones
    EXPORTAR = "exportar"        # reportes PDF y hoja de cálculo
    ADMINISTRAR = "administrar"  # normas, apartados, ítems y usuarios


MATRIZ_PERMISOS: dict[Rol, frozenset[Accion]] = {
    Rol.ADMINISTRADOR: frozenset(Accion),
    Rol.EVALUADOR: frozenset({Accion.CONSULTAR, Accion.EVALUAR, Accion.EXPORTAR}),
    Rol.CONSULTOR: frozenset({Accion.CONSULTAR, Accion.EXPORTAR}),
}


def puede(rol: str | Rol | None, accion: Accion) -> bool:
    """Indica si el rol tiene permiso para la acción. Un rol desconocido no puede nada."""
    try:
        return accion in MATRIZ_PERMISOS[Rol(rol)]
    except ValueError:
        return False
