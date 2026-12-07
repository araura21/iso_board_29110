"""HU-18 (PF-10): brechas (NC o P) con su acción de mejora (RF-12, RN-03)."""
import pytest
from django.urls import reverse

from apps.evaluaciones.models import Respuesta

pytestmark = pytest.mark.django_db


@pytest.fixture
def evaluacion(crear_norma, crear_evaluacion):
    norma = crear_norma("N1", {"P1": 4})
    return crear_evaluacion(norma, {"P1.1.1": "C", "P1.1.2": "NC", "P1.1.3": "P", "P1.1.4": "NA"})


def url(evaluacion):
    return reverse("evaluaciones:brechas", args=[evaluacion.pk])


def respuesta(evaluacion, codigo):
    return Respuesta.objects.get(evaluacion=evaluacion, item__codigo=codigo)


def test_lista_solo_nc_y_p(client, consultor, evaluacion):
    client.force_login(consultor)
    respuesta_http = client.get(url(evaluacion))
    assert [r.item.codigo for r in respuesta_http.context["brechas"]] == ["P1.1.2", "P1.1.3"]
    html = respuesta_http.content.decode()
    assert "No cumple" in html and "Cumple parcialmente" in html
    assert "P1.1.1" not in html and "P1.1.4" not in html


def test_evaluador_registra_y_edita_la_accion(client, evaluador, evaluacion):
    client.force_login(evaluador)
    brecha = respuesta(evaluacion, "P1.1.2")
    for texto in ("Redactar el plan", "Redactar y aprobar el plan"):
        r = client.post(url(evaluacion), {"respuesta": brecha.pk, "accion_mejora": f"  {texto}  "})
        assert r.status_code == 302
        brecha.refresh_from_db()
        assert brecha.accion_mejora == texto
    assert brecha.valor == "NC"  # solo cambia la acción


def test_consultor_ve_pero_no_edita(client, consultor, evaluacion):
    client.force_login(consultor)
    assert 'name="accion_mejora"' not in client.get(url(evaluacion)).content.decode()
    brecha = respuesta(evaluacion, "P1.1.2")
    assert client.post(url(evaluacion), {"respuesta": brecha.pk, "accion_mejora": "x"}).status_code == 403
    brecha.refresh_from_db()
    assert brecha.accion_mejora == ""


def test_evaluacion_cerrada_no_se_edita(client, evaluador, evaluacion):
    evaluacion.cerrada = True
    evaluacion.save()
    client.force_login(evaluador)
    assert 'name="accion_mejora"' not in client.get(url(evaluacion)).content.decode()
    brecha = respuesta(evaluacion, "P1.1.3")
    assert client.post(url(evaluacion), {"respuesta": brecha.pk, "accion_mejora": "x"}).status_code == 403


def test_no_edita_respuestas_que_no_son_brecha_ni_de_otra_evaluacion(
    client, evaluador, evaluacion, crear_norma, crear_evaluacion
):
    otra = crear_evaluacion(crear_norma("N2", {"Q1": 1}), {"Q1.1.1": "NC"})
    client.force_login(evaluador)
    for ajena in (respuesta(evaluacion, "P1.1.1"), respuesta(otra, "Q1.1.1")):
        assert client.post(url(evaluacion), {"respuesta": ajena.pk, "accion_mejora": "x"}).status_code == 404
        ajena.refresh_from_db()
        assert ajena.accion_mejora == ""


def test_detalle_enlaza_a_brechas(client, consultor, evaluacion):
    client.force_login(consultor)
    html = client.get(reverse("evaluaciones:detalle_evaluacion", args=[evaluacion.pk])).content.decode()
    assert url(evaluacion) in html
