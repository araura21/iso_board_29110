"""HU-22 (PF-13): solo el rol administrador administra usuarios y roles (RF-15, RN-04)."""
import pytest
from django.urls import reverse

from apps.cuentas.permisos import Rol

pytestmark = pytest.mark.django_db

LISTA_USUARIOS = reverse("admin:cuentas_usuario_changelist")
NUEVO_USUARIO = reverse("admin:cuentas_usuario_add")


def test_rol_administrador_sin_superusuario_entra_al_panel(client, administrador):
    assert not administrador.is_superuser
    client.force_login(administrador)
    assert client.get(reverse("admin:index")).status_code == 200
    assert client.get(LISTA_USUARIOS).status_code == 200
    assert client.get(reverse("admin:catalogo_norma_changelist")).status_code == 200  # base de HU-21


@pytest.mark.parametrize("rol", [Rol.EVALUADOR, Rol.CONSULTOR])
def test_otros_roles_no_entran_aunque_tengan_is_staff(client, crear_usuario, rol):
    usuario = crear_usuario(rol)
    usuario.is_staff = True  # alguien lo marcó a mano: el rol manda
    usuario.save()
    usuario.refresh_from_db()
    assert not usuario.is_staff
    client.force_login(usuario)
    for url in (reverse("admin:index"), LISTA_USUARIOS, NUEVO_USUARIO):
        respuesta = client.get(url)
        assert respuesta.status_code == 302 and reverse("admin:login") in respuesta.url


def test_administrador_crea_usuario_con_rol_y_contrasena_cifrada(client, administrador, django_user_model):
    client.force_login(administrador)
    respuesta = client.post(NUEVO_USUARIO, {
        "username": "nuevo", "email": "nuevo@ejemplo.test", "rol": Rol.EVALUADOR.value,
        "password1": "Clave-segura-2026", "password2": "Clave-segura-2026",
    })
    assert respuesta.status_code == 302
    nuevo = django_user_model.objects.get(username="nuevo")
    assert nuevo.rol == Rol.EVALUADOR.value and not nuevo.is_staff
    assert nuevo.password != "Clave-segura-2026" and nuevo.check_password("Clave-segura-2026")


def test_cambiar_rol_actualiza_el_acceso_al_panel(evaluador):
    evaluador.rol = Rol.ADMINISTRADOR.value
    evaluador.save()
    assert evaluador.is_staff and evaluador.has_perm("cuentas.change_usuario")
    evaluador.rol = Rol.CONSULTOR.value
    evaluador.save()
    assert not evaluador.is_staff and not evaluador.has_perm("cuentas.change_usuario")


def test_administrador_inactivo_pierde_el_acceso(administrador):
    administrador.is_active = False
    administrador.save()
    assert not administrador.has_perm("cuentas.change_usuario")


def test_formulario_de_usuario_muestra_rol_y_oculta_permisos_de_django(client, administrador, evaluador):
    client.force_login(administrador)
    html = client.get(reverse("admin:cuentas_usuario_change", args=[evaluador.pk])).content.decode()
    assert 'name="rol"' in html and 'name="is_active"' in html
    assert 'name="user_permissions"' not in html and 'name="is_superuser"' not in html


def test_menu_muestra_administracion_solo_al_administrador(client, administrador, evaluador):
    client.force_login(administrador)
    assert reverse("admin:index") in client.get(reverse("evaluaciones:tablero")).content.decode()
    client.force_login(evaluador)
    assert reverse("admin:index") not in client.get(reverse("evaluaciones:tablero")).content.decode()
