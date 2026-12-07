"""HU-11 (PF-05): registrar una organización o proyecto (RF-05)."""
import pytest
from django.urls import reverse

from apps.evaluaciones.models import Organizacion

pytestmark = pytest.mark.django_db

URL = reverse("evaluaciones:registrar_organizacion")


def test_evaluador_registra_organizacion(client, evaluador, perfil):
    client.force_login(evaluador)
    respuesta = client.post(URL, {"nombre": "  Startup X  ", "numero_personas": 6, "perfil_objetivo": perfil.pk})
    organizacion = Organizacion.objects.get()
    assert organizacion.nombre == "Startup X"
    assert respuesta.status_code == 302
    assert respuesta.url == reverse("evaluaciones:tablero_organizacion", args=[organizacion.pk])


@pytest.mark.parametrize("campo", ["nombre", "numero_personas", "perfil_objetivo"])
def test_rechaza_campos_vacios(client, evaluador, perfil, campo):
    datos = {"nombre": "Startup X", "numero_personas": 6, "perfil_objetivo": perfil.pk, campo: ""}
    client.force_login(evaluador)
    respuesta = client.post(URL, datos)
    assert respuesta.status_code == 200
    assert respuesta.context["form"].errors[campo]
    assert not Organizacion.objects.exists()


def test_rechaza_nombre_solo_espacios_y_cero_personas(client, evaluador, perfil):
    client.force_login(evaluador)
    respuesta = client.post(URL, {"nombre": "   ", "numero_personas": 0, "perfil_objetivo": perfil.pk})
    assert set(respuesta.context["form"].errors) == {"nombre", "numero_personas"}
    assert not Organizacion.objects.exists()


def test_advierte_si_supera_25_personas_pero_registra(client, evaluador, perfil):
    client.force_login(evaluador)
    respuesta = client.post(
        URL, {"nombre": "Empresa grande", "numero_personas": 40, "perfil_objetivo": perfil.pk}, follow=True
    )
    assert Organizacion.objects.filter(nombre="Empresa grande").exists()
    assert "25 personas" in respuesta.content.decode()


def test_consultor_no_puede_registrar(client, consultor, perfil):
    client.force_login(consultor)
    assert client.get(URL).status_code == 403
    assert client.post(URL, {"nombre": "X", "numero_personas": 3, "perfil_objetivo": perfil.pk}).status_code == 403
    assert not Organizacion.objects.exists()


def test_anonimo_va_al_login(client):
    assert reverse("cuentas:login") in client.get(URL).url


def test_tablero_muestra_boton_solo_a_quien_puede_registrar(client, evaluador, consultor):
    client.force_login(evaluador)
    assert URL in client.get(reverse("evaluaciones:tablero")).content.decode()
    client.force_login(consultor)
    assert URL not in client.get(reverse("evaluaciones:tablero")).content.decode()
