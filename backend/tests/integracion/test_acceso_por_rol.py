"""HU-03 y RNF-03: inicio de sesión, contraseña con hash y permisos verificados en el servidor."""
import pytest
from django.core.exceptions import PermissionDenied
from django.urls import reverse

from apps.cuentas.decoradores import requiere_permiso
from apps.cuentas.permisos import Accion, Rol

from conftest import CONTRASENA

pytestmark = pytest.mark.django_db


def test_la_contrasena_se_guarda_con_hash(evaluador):
    assert evaluador.password != CONTRASENA
    assert evaluador.password.startswith(("pbkdf2_", "argon2", "bcrypt", "scrypt"))
    assert evaluador.check_password(CONTRASENA)


def test_iniciar_sesion_lleva_al_tablero(client, evaluador):
    respuesta = client.post(reverse("cuentas:login"), {"username": "evaluador", "password": CONTRASENA})
    assert respuesta.status_code == 302
    assert respuesta.url == reverse("evaluaciones:tablero")


def test_credenciales_incorrectas_no_inician_sesion(client, evaluador):
    respuesta = client.post(reverse("cuentas:login"), {"username": "evaluador", "password": "otra"})
    assert respuesta.status_code == 200
    assert "_auth_user_id" not in client.session


def test_cerrar_sesion(client, evaluador):
    client.force_login(evaluador)
    client.post(reverse("cuentas:logout"))
    assert "_auth_user_id" not in client.session


def test_sin_sesion_redirige_al_ingreso(client):
    respuesta = client.get(reverse("evaluaciones:tablero"))
    assert respuesta.status_code == 302
    assert respuesta.url.startswith(reverse("cuentas:login"))


@pytest.mark.parametrize("rol", list(Rol))
def test_los_tres_roles_consultan_el_tablero(client, crear_usuario, rol):
    client.force_login(crear_usuario(rol))
    assert client.get(reverse("evaluaciones:tablero")).status_code == 200


def test_superusuario_queda_como_administrador(django_user_model):
    usuario = django_user_model.objects.create_superuser("raiz", "raiz@ejemplo.test", CONTRASENA)
    assert usuario.rol == Rol.ADMINISTRADOR.value
    assert usuario.puede(Accion.ADMINISTRAR)


def test_usuario_inactivo_no_tiene_permisos(evaluador):
    evaluador.is_active = False
    assert not evaluador.puede(Accion.CONSULTAR)


def test_consultor_no_puede_evaluar_ni_administrar(consultor):
    assert not consultor.puede(Accion.EVALUAR)
    assert not consultor.puede(Accion.ADMINISTRAR)
    assert consultor.puede(Accion.EXPORTAR)


def test_el_decorador_responde_403_sin_permiso(rf, consultor):
    @requiere_permiso(Accion.EVALUAR)
    def vista_de_escritura(request):
        raise AssertionError("no debe ejecutarse")

    peticion = rf.post("/")
    peticion.user = consultor
    with pytest.raises(PermissionDenied):
        vista_de_escritura(peticion)
