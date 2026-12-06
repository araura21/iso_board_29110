"""HU-15, HU-16 y HU-19 con la base de datos: agregados, evidencias, recálculo e historial."""
import datetime
from decimal import Decimal

import pytest

from apps.evaluaciones.models import Evidencia, Respuesta
from apps.evaluaciones.servicios.comparacion import EvaluacionesNoComparables, comparar_evaluaciones, historial
from apps.evaluaciones.servicios.dominio import Estado
from apps.evaluaciones.servicios.resultados import ResultadoEvaluacion, brechas, ultimas_evaluaciones
from apps.evaluaciones.servicios.tablero import resumen_organizacion

pytestmark = pytest.mark.django_db


def test_items_sin_respuesta_cuentan_en_el_total(crear_norma, crear_evaluacion):
    norma = crear_norma("N1", {"P1": 4})
    evaluacion = crear_evaluacion(norma, {"P1.1.1": "C"})
    indicador = ResultadoEvaluacion(evaluacion).indicador
    assert indicador.conteo.total == 4
    assert indicador.porcentaje == Decimal("25")


def test_agregado_por_proceso_incluye_items_de_niveles_inferiores(crear_norma, crear_evaluacion):
    norma = crear_norma("N1", {"P1": 2, "P2": 2})
    evaluacion = crear_evaluacion(norma, {"P1.1.1": "C", "P1.1.2": "C", "P2.1.1": "P", "P2.1.2": "NC"})
    por_proceso = {r.apartado.codigo: r.indicador for r in ResultadoEvaluacion(evaluacion).por_apartado_raiz()}
    assert por_proceso["P1"].porcentaje == Decimal("100")
    assert por_proceso["P2"].porcentaje == Decimal("25")
    assert por_proceso["P2"].estado is Estado.EN_INICIO


def test_cien_por_ciento_exige_evidencia_en_cada_item_c(crear_norma, crear_evaluacion):
    norma = crear_norma("N1", {"P1": 2})
    evaluacion = crear_evaluacion(norma, {"P1.1.1": "C", "P1.1.2": "C"}, con_evidencia={"P1.1.1"})
    resultado = ResultadoEvaluacion(evaluacion)
    assert resultado.indicador.porcentaje == Decimal("100")
    assert resultado.indicador.estado is Estado.CASI_CONFORME
    assert [i.codigo for i in resultado.items_sin_evidencia()] == ["P1.1.2"]

    respuesta = Respuesta.objects.get(evaluacion=evaluacion, item__codigo="P1.1.2")
    Evidencia.objects.create(respuesta=respuesta, tipo=Evidencia.Tipo.ENLACE, ruta="https://ejemplo.test/2")
    assert ResultadoEvaluacion(evaluacion).indicador.estado is Estado.CONFORME


def test_cambiar_una_respuesta_recalcula_la_evaluacion_guardada(crear_norma, crear_evaluacion):
    norma = crear_norma("N1", {"P1": 2})
    evaluacion = crear_evaluacion(norma, {"P1.1.1": "NC", "P1.1.2": "NC"})
    assert evaluacion.estado == Estado.EN_INICIO.value
    assert evaluacion.porcentaje == Decimal("0")

    Respuesta.objects.filter(evaluacion=evaluacion).update(valor="")  # update() no emite señales
    respuesta = Respuesta.objects.get(evaluacion=evaluacion, item__codigo="P1.1.1")
    respuesta.valor = "P"
    respuesta.save()
    evaluacion.refresh_from_db()
    assert evaluacion.porcentaje == Decimal("25")
    assert evaluacion.estado == Estado.EN_INICIO.value


def test_sin_respuestas_la_evaluacion_no_esta_iniciada(crear_norma, crear_evaluacion):
    evaluacion = crear_evaluacion(crear_norma("N1", {"P1": 3}), {})
    assert ResultadoEvaluacion(evaluacion).indicador.estado is Estado.NO_INICIADO


def test_item_inactivo_solo_cuenta_si_ya_tenia_respuesta(crear_norma, crear_evaluacion):
    norma = crear_norma("N1", {"P1": 3})
    evaluacion = crear_evaluacion(norma, {"P1.1.1": "C"})
    norma.apartados.get(codigo="P1.1").items.filter(codigo__in=["P1.1.1", "P1.1.3"]).update(activo=False)
    assert ResultadoEvaluacion(evaluacion).indicador.conteo.total == 2  # P1.1.1 (respondido) y P1.1.2


def test_organizacion_usa_la_ultima_evaluacion_de_cada_norma(crear_norma, crear_evaluacion, organizacion):
    norma_a = crear_norma("A", {"P1": 2})
    norma_b = crear_norma("B", {"P1": 2})
    crear_evaluacion(norma_a, {"P1.1.1": "NC", "P1.1.2": "NC"}, fecha=datetime.date(2026, 11, 1))
    reciente_a = crear_evaluacion(norma_a, {"P1.1.1": "C", "P1.1.2": "C"}, fecha=datetime.date(2026, 12, 1))
    reciente_b = crear_evaluacion(norma_b, {"P1.1.1": "C", "P1.1.2": "NC"})

    assert ultimas_evaluaciones(organizacion) == [reciente_a, reciente_b]
    resumen = resumen_organizacion(organizacion)
    assert resumen.indicador.porcentaje == Decimal("75")  # 3 C de 4 ítems
    assert resumen.grafico_normas.etiquetas == ["A", "B"]
    assert resumen.grafico_normas.valores == [100.0, 50.0]


def test_brechas_son_solo_nc_y_p(crear_norma, crear_evaluacion):
    norma = crear_norma("N1", {"P1": 4})
    evaluacion = crear_evaluacion(norma, {"P1.1.1": "C", "P1.1.2": "P", "P1.1.3": "NC", "P1.1.4": "NA"})
    assert [r.item.codigo for r in brechas(evaluacion)] == ["P1.1.2", "P1.1.3"]


def test_historial_y_comparacion(crear_norma, crear_evaluacion, organizacion):
    norma = crear_norma("N1", {"P1": 2})
    posterior = crear_evaluacion(norma, {"P1.1.1": "C", "P1.1.2": "P"}, fecha=datetime.date(2026, 12, 2))
    anterior = crear_evaluacion(norma, {"P1.1.1": "NC", "P1.1.2": "P"}, fecha=datetime.date(2026, 11, 2))

    assert [p.evaluacion for p in historial(organizacion, norma)] == [anterior, posterior]

    resultado = comparar_evaluaciones(posterior, anterior)  # el orden de los argumentos no importa
    assert resultado.anterior == anterior
    assert resultado.comparacion.diferencia_puntos == Decimal("50")
    assert [(f.codigo, f.antes, f.despues) for f in resultado.filas] == [("P1.1.1", "No cumple", "Cumple")]
    assert resultado.mejoras == 1 and resultado.retrocesos == 0


def test_no_compara_evaluaciones_de_normas_distintas(crear_norma, crear_evaluacion):
    una = crear_evaluacion(crear_norma("A", {"P1": 1}), {})
    otra = crear_evaluacion(crear_norma("B", {"P1": 1}), {})
    with pytest.raises(EvaluacionesNoComparables):
        comparar_evaluaciones(una, otra)
    with pytest.raises(EvaluacionesNoComparables):
        comparar_evaluaciones(una, una)
