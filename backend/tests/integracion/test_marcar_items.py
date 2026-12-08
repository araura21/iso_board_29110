"""HU-13 (PF-07, PNF-01, PNF-02): marcar y cambiar valores de ítems desde la ficha (RF-07, RNF-01, RNF-02)."""
from decimal import Decimal

import pytest
from django.urls import reverse

from apps.catalogo.models import Item
from apps.cuentas.permisos import Rol
from apps.evaluaciones.models import Evaluacion, Respuesta
from apps.evaluaciones.servicios.dominio import Estado

pytestmark = pytest.mark.django_db


@pytest.fixture
def norma(crear_norma):
    return crear_norma("N1", {"P1": 2, "P2": 2})


def test_marcar_desde_ficha_en_dos_clics_crea_evaluacion_y_guarda(client, evaluador, organizacion, norma):
    """RNF-01: clic 1 desde la ficha a la lista; clic 2 marca el ítem sin pasos previos."""
    client.force_login(evaluador)
    ficha_html = client.get(reverse("catalogo:ficha", args=[norma.codigo])).content.decode()
    url_lista = reverse("evaluaciones:lista_verificacion", args=[norma.pk])
    assert url_lista in ficha_html

    item = Item.objects.get(apartado__norma=norma, codigo="P1.1.1")
    lista_html = client.get(url_lista).content.decode()
    url_marcar = reverse("evaluaciones:marcar_item", args=[norma.pk, item.pk])
    assert url_marcar in lista_html

    respuesta = client.post(url_marcar, {"organizacion": organizacion.pk, "valor": "C"})
    assert respuesta.status_code == 302
    assert Evaluacion.objects.filter(organizacion=organizacion, norma=norma, evaluador=evaluador).count() == 1
    evaluacion = Evaluacion.objects.get(organizacion=organizacion, norma=norma)
    assert Respuesta.objects.get(evaluacion=evaluacion, item=item).valor == "C"
    assert evaluacion.porcentaje == Decimal("25.0000")
    assert evaluacion.estado == Estado.EN_INICIO.value


def test_cambiar_los_cuatro_valores_y_quitar_respuesta_recalcula_tablero(client, evaluador, organizacion, norma):
    """PF-07: marcar C, P, NC, NA, cambiar de valor y verificar recálculo en el tablero."""
    client.force_login(evaluador)
    items = list(Item.objects.filter(apartado__norma=norma).order_by("codigo"))
    url_0 = reverse("evaluaciones:marcar_item", args=[norma.pk, items[0].pk])
    client.post(url_0, {"organizacion": organizacion.pk, "valor": "C"})
    evaluacion = Evaluacion.objects.get(organizacion=organizacion, norma=norma)

    for item, valor in zip(items[1:], ("P", "NC", "NA")):
        url = reverse("evaluaciones:marcar_item", args=[norma.pk, item.pk])
        assert client.post(url, {"evaluacion": evaluacion.pk, "valor": valor}).status_code == 302

    # C=1, P=1, NC=1, NA=1 → (1 + 0.5) / (4 - 1) × 100 = 50 % (En progreso)
    evaluacion.refresh_from_db()
    assert evaluacion.porcentaje == Decimal("50.0000")
    assert evaluacion.estado == Estado.EN_PROGRESO.value

    # Cambiar NC → C y confirmar que el tablero refleja 83,3 % (Casi conforme)
    url_2 = reverse("evaluaciones:marcar_item", args=[norma.pk, items[2].pk])
    client.post(url_2, {"evaluacion": evaluacion.pk, "valor": "C"})
    evaluacion.refresh_from_db()
    assert evaluacion.estado == Estado.CASI_CONFORME.value
    tablero_html = client.get(reverse("evaluaciones:tablero_organizacion", args=[organizacion.pk])).content.decode()
    assert "83,3 %" in tablero_html and "Casi conforme" in tablero_html

    # Quitar respuesta (valor vacío) vuelve a contar el ítem sin respuesta
    client.post(url_2, {"evaluacion": evaluacion.pk, "valor": ""})
    assert Respuesta.objects.get(evaluacion=evaluacion, item=items[2]).valor == ""
    evaluacion.refresh_from_db()
    assert evaluacion.porcentaje == Decimal("50.0000")


def test_marcar_por_htmx_devuelve_fila_y_resumen_actualizado(client, evaluador, organizacion, norma):
    client.force_login(evaluador)
    item = Item.objects.get(apartado__norma=norma, codigo="P1.1.1")
    url = reverse("evaluaciones:marcar_item", args=[norma.pk, item.pk])
    respuesta = client.post(
        url,
        {"organizacion": organizacion.pk, "valor": "C"},
        HTTP_HX_REQUEST="true",
    )
    html = respuesta.content.decode()
    assert respuesta.status_code == 200
    assert f'id="item-{item.pk}"' in html
    assert 'id="resumen-evaluacion"' in html
    assert 'hx-swap-oob="outerHTML"' in html
    assert "25,0 %" in html


def test_consultor_no_puede_marcar_crear_ni_cerrar_evaluacion(client, consultor, organizacion, norma, crear_evaluacion):
    evaluacion = crear_evaluacion(norma, {"P1.1.1": "C"})
    item = Item.objects.get(apartado__norma=norma, codigo="P1.1.2")
    client.force_login(consultor)

    # En la vista de lista el consultor ve solo lectura (sin formulario de marcado).
    lista_html = client.get(reverse("evaluaciones:lista_verificacion", args=[norma.pk])).content.decode()
    assert reverse("evaluaciones:marcar_item", args=[norma.pk, item.pk]) not in lista_html

    assert client.post(
        reverse("evaluaciones:marcar_item", args=[norma.pk, item.pk]),
        {"evaluacion": evaluacion.pk, "valor": "C"},
    ).status_code == 403
    assert client.post(
        reverse("evaluaciones:crear_evaluacion"),
        {"organizacion": organizacion.pk, "norma": norma.pk},
    ).status_code == 403
    assert client.post(reverse("evaluaciones:cerrar_evaluacion", args=[evaluacion.pk])).status_code == 403


@pytest.mark.parametrize("rol", [Rol.ADMINISTRADOR, Rol.EVALUADOR])
def test_administrador_y_evaluador_crean_y_cierran_evaluacion(client, crear_usuario, organizacion, norma, rol):
    usuario = crear_usuario(rol)
    client.force_login(usuario)
    respuesta = client.post(
        reverse("evaluaciones:crear_evaluacion"),
        {"organizacion": organizacion.pk, "norma": norma.pk, "fecha": "2026-12-07"},
    )
    assert respuesta.status_code == 302
    evaluacion = Evaluacion.objects.get(organizacion=organizacion, norma=norma, evaluador=usuario)
    assert not evaluacion.cerrada

    cierre = client.post(reverse("evaluaciones:cerrar_evaluacion", args=[evaluacion.pk]))
    assert cierre.status_code == 302
    evaluacion.refresh_from_db()
    assert evaluacion.cerrada


def test_evaluacion_cerrada_no_permite_marcar_items(client, evaluador, norma, crear_evaluacion):
    evaluacion = crear_evaluacion(norma, {"P1.1.1": "C"})
    evaluacion.cerrada = True
    evaluacion.save(update_fields=["cerrada"])
    item = Item.objects.get(apartado__norma=norma, codigo="P1.1.2")

    client.force_login(evaluador)
    respuesta = client.post(
        reverse("evaluaciones:marcar_item", args=[norma.pk, item.pk]),
        {"evaluacion": evaluacion.pk, "valor": "C"},
    )
    assert respuesta.status_code == 403
    assert not Respuesta.objects.filter(evaluacion=evaluacion, item=item).exists()


def test_valor_invalido_e_item_de_otra_norma_son_rechazados(client, evaluador, crear_norma, crear_evaluacion, norma):
    otra_norma = crear_norma("N2", {"Q1": 1})
    evaluacion = crear_evaluacion(norma, {})
    item_n1 = Item.objects.get(apartado__norma=norma, codigo="P1.1.1")
    item_n2 = Item.objects.get(apartado__norma=otra_norma, codigo="Q1.1.1")

    client.force_login(evaluador)
    # Valor no permitido → 400
    assert client.post(
        reverse("evaluaciones:marcar_item", args=[norma.pk, item_n1.pk]),
        {"evaluacion": evaluacion.pk, "valor": "X"},
    ).status_code == 400
    # Ítem de otra norma → 404
    assert client.post(
        reverse("evaluaciones:marcar_item", args=[norma.pk, item_n2.pk]),
        {"evaluacion": evaluacion.pk, "valor": "C"},
    ).status_code == 404
