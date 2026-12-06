"""Estado de aplicación de una norma (RN-02, HU-16).

Los umbrales son la convención académica de la actividad y se comparan sin
redondear: menos de 40 es En inicio, menos de 80 En progreso y menos de 100
Casi conforme.
"""
from decimal import Decimal

from .calculo import Conteo, calcular_cumplimiento
from .dominio import Estado

# (límite superior excluido, estado) en orden ascendente.
UMBRALES: tuple[tuple[Decimal, Estado], ...] = (
    (Decimal("40"), Estado.EN_INICIO),
    (Decimal("80"), Estado.EN_PROGRESO),
    (Decimal("100"), Estado.CASI_CONFORME),
)


def determinar_estado(conteo: Conteo, evidencias_completas: bool = True) -> Estado:
    """Asigna el estado según el conteo de respuestas.

    - Sin ninguna respuesta: No iniciado.
    - Con respuestas pero sin ítems aplicables: Sin ítems aplicables.
    - Con respuestas y 0 %: En inicio, porque la norma sí fue revisada.
    - 100 % sin evidencia en algún ítem C: Casi conforme hasta adjuntarla.
    """
    if conteo.respondidos == 0:
        return Estado.NO_INICIADO

    porcentaje = calcular_cumplimiento(conteo)
    if porcentaje is None:
        return Estado.SIN_APLICABLES

    for limite, estado in UMBRALES:
        if porcentaje < limite:
            return estado
    return Estado.CONFORME if evidencias_completas else Estado.CASI_CONFORME
