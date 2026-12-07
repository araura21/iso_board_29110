"""Pruebas de integración de la biblioteca (HU-04, HU-05, HU-06, HU-07, HU-09, HU-10)."""
import pytest
from django.urls import reverse

from apps.catalogo.models import Norma, TipoDocumento

pytestmark = pytest.mark.django_db


@pytest.fixture
def norma_catalogo(familia):
    tipo = TipoDocumento.objects.create(familia=familia, clave="guias", nombre="Guías", orden=1)
    return Norma.objects.create(
        familia=familia,
        codigo="29110-X-1",
        titulo="Guía de ejemplo",
        edicion="2026",
        tipo=tipo,
        proposito="Probar la biblioteca.",
        introduccion="Texto introductorio de prueba para búsqueda.",
        contenido_principal="Contenido principal de prueba.",
        audiencia="VSE de prueba.",
        enlace_oficial="https://www.iso.org/standard/00000.html",
        tipo_acceso=Norma.TipoAcceso.GRATUITO,
        fuentes="ISO/IEC. Ejemplo. https://www.iso.org/standard/00000.html",
        activa=True,
    )


def test_biblioteca_muestra_normas_por_grupo(client, consultor, norma_catalogo):
    client.force_login(consultor)
    resp = client.get(reverse("catalogo:biblioteca"))
    assert resp.status_code == 200
    contenido = resp.content.decode()
    assert "Guías" in contenido
    assert "29110-X-1" in contenido
    assert "Guía de ejemplo" in contenido


def test_busqueda_encuentra_por_codigo_titulo_o_introduccion(client, consultor, norma_catalogo):
    client.force_login(consultor)
    for termino in ["29110-X-1", "ejemplo", "introductorio"]:
        resp = client.get(reverse("catalogo:buscar"), {"q": termino})
        assert resp.status_code == 200
        assert "29110-X-1" in resp.content.decode()


def test_busqueda_sin_resultados_muestra_mensaje(client, consultor, norma_catalogo):
    client.force_login(consultor)
    resp = client.get(reverse("catalogo:buscar"), {"q": "no-existe-xyz"})
    assert resp.status_code == 200
    assert "No se encontraron normas" in resp.content.decode()


def test_ficha_muestra_campos_y_enlace_oficial(client, consultor, norma_catalogo):
    client.force_login(consultor)
    resp = client.get(reverse("catalogo:ficha", args=[norma_catalogo.codigo]))
    assert resp.status_code == 200
    html = resp.content.decode()
    for texto in ["29110-X-1", "Guía de ejemplo", "2026", "Probar la biblioteca.",
                  "Texto introductorio", "Contenido principal", "VSE de prueba.",
                  "Descargar o consultar norma", "Gratuito"]:
        assert texto in html
    assert "https://www.iso.org/standard/00000.html" in html


def test_guia_muestra_indice_y_navegacion(client, consultor, norma_catalogo, familia):
    tipo = norma_catalogo.tipo
    Norma.objects.create(familia=familia, codigo="29110-X-2", titulo="Otra guía", tipo=tipo, activa=True)
    client.force_login(consultor)
    resp = client.get(reverse("catalogo:guia"))
    assert resp.status_code == 200
    html = resp.content.decode()
    assert "Índice general" in html
    assert "Siguiente" in html


def test_mapa_muestra_enlaces_a_fichas(client, consultor, norma_catalogo):
    client.force_login(consultor)
    resp = client.get(reverse("catalogo:mapa"))
    assert resp.status_code == 200
    html = resp.content.decode()
    assert "Mapa de la familia" in html
    assert reverse("catalogo:ficha", args=[norma_catalogo.codigo]) in html


def test_catalogo_exige_sesion(client):
    resp = client.get(reverse("catalogo:biblioteca"))
    assert resp.status_code == 302
