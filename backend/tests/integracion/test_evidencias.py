"""HU-14 (PF-08): evidencias (archivos y enlaces), observación, responsable y fecha (RF-08, RN-02, RN-04)."""
import datetime

import pytest
from django.core.files.uploadedfile import SimpleUploadedFile
from django.urls import reverse

from apps.catalogo.models import Item
from apps.evaluaciones.models import Evidencia, Respuesta
from apps.evaluaciones.servicios.dominio import Estado
from apps.evaluaciones.servicios.evidencias import TAMANO_MAXIMO_BYTES, ruta_archivo_segura

pytestmark = pytest.mark.django_db


@pytest.fixture
def media_temporal(settings, tmp_path):
    settings.MEDIA_ROOT = tmp_path
    return tmp_path


@pytest.fixture
def contexto_item(crear_norma, crear_evaluacion):
    norma = crear_norma("N1", {"P1": 1})
    evaluacion = crear_evaluacion(norma, {"P1.1.1": "C"})
    item = Item.objects.get(apartado__norma=norma, codigo="P1.1.1")
    return norma, evaluacion, item


def test_guardar_observacion_responsable_y_fecha(client, evaluador, contexto_item):
    _, evaluacion, item = contexto_item
    client.force_login(evaluador)
    url = reverse("evaluaciones:item_evidencias", args=[evaluacion.pk, item.pk])

    respuesta = client.post(
        url,
        {
            "accion": "detalle",
            "observacion": "Se verificó el plan del proyecto en el repositorio.",
            "responsable": "Zaith Manangón (GP)",
            "fecha": "2026-12-07",
        },
    )
    assert respuesta.status_code == 302
    reg = Respuesta.objects.get(evaluacion=evaluacion, item=item)
    assert reg.observacion == "Se verificó el plan del proyecto en el repositorio."
    assert reg.responsable == "Zaith Manangón (GP)"
    assert reg.fecha == datetime.date(2026, 12, 7)
    # El valor de la respuesta no se pierde al actualizar metadatos.
    assert reg.valor == "C"


def test_adjuntar_varias_evidencias_archivo_y_enlace_pasa_a_conforme(
    client, evaluador, consultor, contexto_item, media_temporal
):
    _, evaluacion, item = contexto_item
    # 100 % sin evidencia → Casi conforme (RN-02)
    assert evaluacion.estado == Estado.CASI_CONFORME.value

    client.force_login(evaluador)
    url = reverse("evaluaciones:item_evidencias", args=[evaluacion.pk, item.pk])

    # 1. Adjuntar archivo PDF válido
    pdf = SimpleUploadedFile("acta.pdf", b"%PDF-1.4 contenido de prueba", content_type="application/pdf")
    r_archivo = client.post(url, {"accion": "archivo", "archivo": pdf, "descripcion": "Acta firmada"})
    assert r_archivo.status_code == 302

    # 2. Adjuntar enlace https en el mismo ítem (admite múltiples de ambos tipos)
    r_enlace = client.post(
        url,
        {"accion": "enlace", "url": "https://github.com/araura21/iso_board_29110", "descripcion": "Repositorio"},
    )
    assert r_enlace.status_code == 302

    respuesta_item = Respuesta.objects.get(evaluacion=evaluacion, item=item)
    assert respuesta_item.evidencias.count() == 2
    ev_archivo = respuesta_item.evidencias.get(tipo=Evidencia.Tipo.ARCHIVO)
    assert (media_temporal / ev_archivo.ruta).is_file()

    # Al contar con evidencia en el ítem C al 100 %, el estado pasa a Conforme.
    evaluacion.refresh_from_db()
    assert evaluacion.estado == Estado.CONFORME.value

    # El consultor puede consultar y descargar el archivo adjunto.
    client.force_login(consultor)
    descarga = client.get(reverse("evaluaciones:descargar_evidencia", args=[ev_archivo.pk]))
    assert descarga.status_code == 200
    assert b"%PDF-1.4" in b"".join(descarga.streaming_content)


def test_eliminar_evidencia_borra_archivo_y_recalcula_estado(client, evaluador, contexto_item, media_temporal):
    _, evaluacion, item = contexto_item
    client.force_login(evaluador)
    url = reverse("evaluaciones:item_evidencias", args=[evaluacion.pk, item.pk])
    archivo = SimpleUploadedFile("plan.txt", b"plan del proyecto", content_type="text/plain")
    client.post(url, {"accion": "archivo", "archivo": archivo})

    evaluacion.refresh_from_db()
    assert evaluacion.estado == Estado.CONFORME.value
    ev = Evidencia.objects.get(respuesta__evaluacion=evaluacion)
    ruta_disco = media_temporal / ev.ruta
    assert ruta_disco.is_file()

    borrado = client.post(reverse("evaluaciones:eliminar_evidencia", args=[ev.pk]))
    assert borrado.status_code == 302
    assert not Evidencia.objects.filter(pk=ev.pk).exists()
    assert not ruta_disco.exists()
    evaluacion.refresh_from_db()
    assert evaluacion.estado == Estado.CASI_CONFORME.value


@pytest.mark.parametrize("url_invalida", ["javascript:alert(1)", "ftp://servidor/archivo", "file:///etc/passwd", "sin-esquema"])
def test_rechaza_enlaces_que_no_son_http_ni_https(client, evaluador, contexto_item, url_invalida):
    _, evaluacion, item = contexto_item
    client.force_login(evaluador)
    url = reverse("evaluaciones:item_evidencias", args=[evaluacion.pk, item.pk])
    respuesta = client.post(url, {"accion": "enlace", "url": url_invalida})
    assert respuesta.status_code == 200
    assert Evidencia.objects.count() == 0


def test_rechaza_archivos_con_extension_prohibida_vacios_o_muy_grandes(client, evaluador, contexto_item, media_temporal):
    _, evaluacion, item = contexto_item
    client.force_login(evaluador)
    url = reverse("evaluaciones:item_evidencias", args=[evaluacion.pk, item.pk])

    ejecutable = SimpleUploadedFile("script.exe", b"MZ...", content_type="application/octet-stream")
    assert client.post(url, {"accion": "archivo", "archivo": ejecutable}).status_code == 200
    assert Evidencia.objects.count() == 0

    vacio = SimpleUploadedFile("vacio.pdf", b"", content_type="application/pdf")
    assert client.post(url, {"accion": "archivo", "archivo": vacio}).status_code == 200
    assert Evidencia.objects.count() == 0

    grande = SimpleUploadedFile("pesado.pdf", b"a" * (TAMANO_MAXIMO_BYTES + 1), content_type="application/pdf")
    assert client.post(url, {"accion": "archivo", "archivo": grande}).status_code == 200
    assert Evidencia.objects.count() == 0


def test_ruta_archivo_segura_bloquea_path_traversal(media_temporal):
    assert ruta_archivo_segura("../settings.py") is None
    assert ruta_archivo_segura("/etc/passwd") is None
    assert ruta_archivo_segura("evidencias/ok.pdf") == (media_temporal / "evidencias/ok.pdf").resolve()


def test_consultor_y_evaluacion_cerrada_no_pueden_modificar_evidencias(
    client, consultor, evaluador, contexto_item, media_temporal
):
    _, evaluacion, item = contexto_item
    respuesta_item = Respuesta.objects.get(evaluacion=evaluacion, item=item)
    ev = Evidencia.objects.create(respuesta=respuesta_item, tipo=Evidencia.Tipo.ENLACE, ruta="https://ejemplo.test/doc")
    url = reverse("evaluaciones:item_evidencias", args=[evaluacion.pk, item.pk])
    url_borrar = reverse("evaluaciones:eliminar_evidencia", args=[ev.pk])

    # Consultor ve solo lectura (200 en GET, 403 en POST)
    client.force_login(consultor)
    assert client.get(url).status_code == 200
    assert client.post(url, {"accion": "detalle", "observacion": "No debe guardar"}).status_code == 403
    assert client.post(url, {"accion": "enlace", "url": "https://ejemplo.test/otro"}).status_code == 403
    assert client.post(url_borrar).status_code == 403

    # Evaluación cerrada tampoco permite editar ni al evaluador
    evaluacion.cerrada = True
    evaluacion.save(update_fields=["cerrada"])
    client.force_login(evaluador)
    assert client.post(url, {"accion": "detalle", "observacion": "Tarde"}).status_code == 403
    assert client.post(url_borrar).status_code == 403


def test_abrir_item_evidencias_exige_post(client, evaluador, organizacion, crear_norma):
    norma = crear_norma("N-POST", {"P1": 1})
    item = Item.objects.get(apartado__norma=norma, codigo="P1.1.1")
    url = reverse("evaluaciones:abrir_item_evidencias", args=[norma.pk, item.pk])

    client.force_login(evaluador)
    # GET no debe crear evaluaciones ni permitir la operación (405)
    assert client.get(url).status_code == 405
    # POST crea/obtiene la evaluación abierta y redirige al detalle de evidencias del ítem
    resp = client.post(url, {"organizacion": organizacion.pk})
    assert resp.status_code == 302
    assert f"/item/{item.pk}/" in resp.url


def test_conforme_exige_evidencia_en_cada_item_cumplido(client, evaluador, crear_norma, crear_evaluacion):
    """RN-02: con 100 % (todos C), basta un ítem C sin evidencia para permanecer en Casi conforme."""
    norma = crear_norma("N-DOS", {"P1": 2})
    evaluacion = crear_evaluacion(norma, {"P1.1.1": "C", "P1.1.2": "C"})
    item_1 = Item.objects.get(apartado__norma=norma, codigo="P1.1.1")
    item_2 = Item.objects.get(apartado__norma=norma, codigo="P1.1.2")

    assert evaluacion.porcentaje == 100
    assert evaluacion.estado == Estado.CASI_CONFORME.value

    client.force_login(evaluador)
    # Adjuntar evidencia solo al primer ítem: sigue en Casi conforme porque falta en P1.1.2
    url_1 = reverse("evaluaciones:item_evidencias", args=[evaluacion.pk, item_1.pk])
    assert client.post(url_1, {"accion": "enlace", "url": "https://ejemplo.test/ev1"}).status_code == 302
    evaluacion.refresh_from_db()
    assert evaluacion.estado == Estado.CASI_CONFORME.value

    # El detalle lista P1.1.2 como evidencia faltante, pero ya no P1.1.1
    detalle_html = client.get(reverse("evaluaciones:detalle_evaluacion", args=[evaluacion.pk])).content.decode()
    assert "P1.1.2" in detalle_html and "Evidencias que faltan" in detalle_html

    # Al adjuntar evidencia al segundo ítem cumplido, pasa a Conforme
    url_2 = reverse("evaluaciones:item_evidencias", args=[evaluacion.pk, item_2.pk])
    assert client.post(url_2, {"accion": "enlace", "url": "https://ejemplo.test/ev2"}).status_code == 302
    evaluacion.refresh_from_db()
    assert evaluacion.estado == Estado.CONFORME.value


def test_campo_fecha_se_muestra_en_formato_iso_para_input_date():
    # <input type="date"> solo acepta AAAA-MM-DD; con el formato local (dd/mm/aaaa) el navegador
    # lo muestra vacío y, al volver a guardar, la fecha se pierde.
    from apps.evaluaciones.forms import DetalleRespuestaForm

    html = str(DetalleRespuestaForm(initial={"fecha": datetime.date(2026, 12, 10)})["fecha"])
    assert 'value="2026-12-10"' in html
