"""HU-20 (PF-11): exportar el estado a PDF y hoja de cálculo con fecha y responsable."""
from io import BytesIO

import pytest
from django.urls import reverse
from openpyxl import load_workbook

from apps.cuentas.permisos import Rol
from apps.reportes.servicios.datos import construir_reporte

pytestmark = pytest.mark.django_db


@pytest.fixture
def organizacion_evaluada(crear_norma, crear_evaluacion, organizacion):
    norma = crear_norma("N1", {"P1": 2})
    crear_evaluacion(norma, {"P1.1.1": "C", "P1.1.2": "NC"}, accion_mejora="Definir plan")
    return organizacion


def test_reporte_contiene_estado_por_norma_fecha_y_responsable(organizacion_evaluada):
    reporte = construir_reporte(organizacion_evaluada, generado_por="Ana Pérez")
    assert reporte.generado_por == "Ana Pérez"
    assert reporte.generado_el_texto
    norma = reporte.normas[0]
    assert (norma.resumen.codigo, norma.resumen.porcentaje, norma.resumen.estado) == ("N1", "50,0 %", "En progreso")
    assert norma.fecha == "01/12/2026" and norma.evaluador == "evaluador"
    assert [(b.codigo, b.valor, b.accion_mejora) for b in norma.brechas] == [("P1.1.2", "No cumple", "Definir plan")]


@pytest.mark.parametrize("rol", list(Rol))
def test_los_tres_roles_exportan_pdf(client, crear_usuario, organizacion_evaluada, rol):
    client.force_login(crear_usuario(rol, username=f"exporta-{rol.value}"))
    respuesta = client.get(reverse("reportes:exportar", args=[organizacion_evaluada.pk, "pdf"]))
    assert respuesta.status_code == 200
    assert respuesta["Content-Type"] == "application/pdf"
    assert respuesta.content.startswith(b"%PDF")
    assert "attachment" in respuesta["Content-Disposition"]


def test_hoja_de_calculo_incluye_fecha_responsable_y_brechas(client, evaluador, organizacion_evaluada):
    evaluador.first_name, evaluador.last_name = "Eva", "Luadora"
    evaluador.save()
    client.force_login(evaluador)
    respuesta = client.get(reverse("reportes:exportar", args=[organizacion_evaluada.pk, "xlsx"]))
    libro = load_workbook(BytesIO(respuesta.content))
    assert libro.sheetnames == ["Resumen", "Procesos", "Brechas"]

    celdas = [c for fila in libro["Resumen"].iter_rows(values_only=True) for c in fila if c is not None]
    assert "Fecha de generación" in celdas
    assert "Responsable" in celdas and "Eva Luadora" in celdas
    assert "N1" in celdas and "50,0 %" in celdas
    assert list(libro["Brechas"].iter_rows(values_only=True))[1][1] == "P1.1.2"


def test_organizacion_sin_evaluaciones_tambien_exporta(client, consultor, organizacion):
    client.force_login(consultor)
    respuesta = client.get(reverse("reportes:exportar", args=[organizacion.pk, "pdf"]))
    assert respuesta.status_code == 200


def test_formato_desconocido_da_404(client, consultor, organizacion):
    client.force_login(consultor)
    assert client.get(reverse("reportes:exportar", args=[organizacion.pk, "doc"])).status_code == 404


def test_exportar_exige_sesion(client, organizacion):
    respuesta = client.get(reverse("reportes:exportar", args=[organizacion.pk, "pdf"]))
    assert respuesta.status_code == 302
