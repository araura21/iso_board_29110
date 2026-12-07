"""HU-12 (PF-06): lista de verificación de una norma por proceso, actividad y tarea (RF-06)."""
import pytest
from django.urls import reverse

from apps.catalogo.models import Apartado, Item, Norma
from apps.catalogo.servicios.lista import arbol_lista

pytestmark = pytest.mark.django_db


@pytest.fixture
def norma(crear_norma):
    norma = crear_norma("N1", {"P1": 2, "P2": 1})
    # Un nivel más (tarea) bajo la actividad de P2, para probar profundidad libre.
    actividad = Apartado.objects.get(norma=norma, codigo="P2.1")
    tarea = Apartado.objects.create(norma=norma, padre=actividad, codigo="P2.1.T", nombre="Tarea", orden=5)
    Item.objects.create(apartado=tarea, codigo="P2.1.T.1", enunciado="Ítem de tarea")
    return norma


def test_arbol_respeta_jerarquia_y_orden_en_dos_consultas(norma, django_assert_num_queries):
    with django_assert_num_queries(2):
        arbol = arbol_lista(norma)
    assert [n.apartado.codigo for n in arbol] == ["P1", "P2"]
    p1_actividad = arbol[0].hijos[0]
    assert p1_actividad.apartado.codigo == "P1.1"
    assert [i.codigo for i in p1_actividad.items] == ["P1.1.1", "P1.1.2"]
    tarea = arbol[1].hijos[0].hijos[0]
    assert tarea.apartado.codigo == "P2.1.T" and [i.codigo for i in tarea.items] == ["P2.1.T.1"]
    assert arbol[1].total_items == 2


def test_oculta_items_inactivos(norma):
    Item.objects.filter(codigo="P1.1.2").update(activo=False)
    arbol = arbol_lista(norma)
    assert [i.codigo for i in arbol[0].hijos[0].items] == ["P1.1.1"]


def test_pagina_muestra_la_jerarquia(client, consultor, norma):
    client.force_login(consultor)
    respuesta = client.get(reverse("evaluaciones:lista_verificacion", args=[norma.pk]))
    html = respuesta.content.decode()
    assert respuesta.status_code == 200
    for texto in ("Proceso P1", "P1.1", "P1.1.2", "Enunciado 2", "P2.1.T", "Ítem de tarea"):
        assert texto in html
    assert html.index("P1.1.1") < html.index("P2.1.T.1")


def test_norma_sin_items_avisa(client, consultor, familia):
    vacia = Norma.objects.create(familia=familia, codigo="N-VACIA", titulo="Sin lista")
    client.force_login(consultor)
    html = client.get(reverse("evaluaciones:lista_verificacion", args=[vacia.pk])).content.decode()
    assert "todavía no tiene ítems" in html


def test_indice_enlaza_cada_norma_activa(client, consultor, norma, familia):
    Norma.objects.create(familia=familia, codigo="N-INACTIVA", titulo="Inactiva", activa=False)
    client.force_login(consultor)
    html = client.get(reverse("evaluaciones:listas")).content.decode()
    assert reverse("evaluaciones:lista_verificacion", args=[norma.pk]) in html
    assert "N-INACTIVA" not in html


def test_anonimo_va_al_login(client, norma):
    respuesta = client.get(reverse("evaluaciones:lista_verificacion", args=[norma.pk]))
    assert reverse("cuentas:login") in respuesta.url


def test_ficha_enlaza_a_su_lista(client, consultor, norma):
    client.force_login(consultor)
    html = client.get(reverse("catalogo:ficha", args=[norma.codigo])).content.decode()
    assert reverse("evaluaciones:lista_verificacion", args=[norma.pk]) in html
