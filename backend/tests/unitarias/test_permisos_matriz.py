"""HU-03: matriz de permisos de RN-04."""
import pytest

from apps.cuentas.permisos import Accion, Rol, puede

SI, NO = True, False
MATRIZ_ESPERADA = {
    # acción: (administrador, evaluador, consultor)
    Accion.CONSULTAR: (SI, SI, SI),
    Accion.EVALUAR: (SI, SI, NO),
    Accion.EXPORTAR: (SI, SI, SI),
    Accion.ADMINISTRAR: (SI, NO, NO),
}


@pytest.mark.parametrize("accion, esperado", MATRIZ_ESPERADA.items())
def test_matriz_rn04(accion, esperado):
    roles = (Rol.ADMINISTRADOR, Rol.EVALUADOR, Rol.CONSULTOR)
    assert tuple(puede(rol, accion) for rol in roles) == esperado


@pytest.mark.parametrize("rol", [None, "", "invitado"])
def test_rol_desconocido_no_puede_nada(rol):
    assert not any(puede(rol, accion) for accion in Accion)


def test_acepta_el_rol_como_texto_guardado_en_la_base():
    assert puede("evaluador", Accion.EVALUAR)
