"""HU-17 (PF-09) y HU-19 (PF-12): páginas del tablero e historial."""
import datetime

import pytest
from django.urls import reverse

pytestmark = pytest.mark.django_db


@pytest.fixture
def datos(crear_norma, crear_evaluacion, organizacion):
    norma = crear_norma("N1", {"P1": 2, "P2": 2})
    anterior = crear_evaluacion(norma, {"P1.1.1": "NC"}, fecha=datetime.date(2026, 11, 20))
    posterior = crear_evaluacion(
        norma, {"P1.1.1": "C", "P1.1.2": "C", "P2.1.1": "P", "P2.1.2": "NC"}, fecha=datetime.date(2026, 12, 1)
    )
    return organizacion, norma, anterior, posterior


def test_tablero_lista_organizaciones_con_porcentaje_y_estado(client, consultor, datos):
    client.force_login(consultor)
    html = client.get(reverse("evaluaciones:tablero")).content.decode()
    assert "Organización de prueba" in html
    assert "62,5 %" in html and "En progreso" in html


def test_tablero_de_organizacion_muestra_indicadores_y_graficos(client, consultor, datos):
    organizacion, *_ = datos
    client.force_login(consultor)
    respuesta = client.get(reverse("evaluaciones:tablero_organizacion", args=[organizacion.pk]))
    html = respuesta.content.decode()
    assert respuesta.status_code == 200
    assert 'data-grafico="bar"' in html and 'data-grafico="doughnut"' in html
    assert 'id="grafico-normas-datos"' in html
    assert respuesta.context["resumen"].indicador.conteo.brechas == 2


def test_detalle_de_evaluacion_muestra_procesos(client, consultor, datos):
    *_, posterior = datos
    client.force_login(consultor)
    respuesta = client.get(reverse("evaluaciones:detalle_evaluacion", args=[posterior.pk]))
    html = respuesta.content.decode()
    assert "Proceso P1" in html and "100,0 %" in html
    assert "Evidencias que faltan" in html  # los ítems C no tienen evidencia


def test_historial_compara_dos_evaluaciones(client, consultor, datos):
    organizacion, norma, anterior, posterior = datos
    client.force_login(consultor)
    url = reverse("evaluaciones:historial", args=[organizacion.pk, norma.pk])
    respuesta = client.get(url, {"anterior": anterior.pk, "posterior": posterior.pk})
    resultado = respuesta.context["resultado"]
    assert resultado is not None
    assert resultado.mejoras == 3  # P1.1.1 NC→C; P1.1.2 y P2.1.1 sin respuesta→C/P
    assert 'data-grafico="line"' in respuesta.content.decode()


def test_historial_rechaza_la_misma_evaluacion_dos_veces(client, consultor, datos):
    organizacion, norma, anterior, _ = datos
    client.force_login(consultor)
    url = reverse("evaluaciones:historial", args=[organizacion.pk, norma.pk])
    respuesta = client.get(url, {"anterior": anterior.pk, "posterior": anterior.pk})
    assert respuesta.context["resultado"] is None
    assert "Seleccione dos evaluaciones distintas" in respuesta.content.decode()


def test_organizacion_inexistente_da_404(client, consultor):
    client.force_login(consultor)
    assert client.get(reverse("evaluaciones:tablero_organizacion", args=[999])).status_code == 404
