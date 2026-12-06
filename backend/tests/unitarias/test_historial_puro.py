"""HU-19: comparación pura de respuestas e indicadores."""
from decimal import Decimal

from apps.evaluaciones.servicios.calculo import Conteo
from apps.evaluaciones.servicios.dominio import Valor
from apps.evaluaciones.servicios.historial import Tendencia, comparar, comparar_respuestas
from apps.evaluaciones.servicios.indicadores import construir_indicador


def test_solo_lista_los_items_que_cambiaron_ordenados_por_codigo():
    antes = {"B": "NC", "A": "P", "C": "C"}
    despues = {"B": "C", "A": "P", "C": "NC"}
    cambios = comparar_respuestas(antes, despues)
    assert [(c.codigo, c.antes, c.despues, c.tendencia) for c in cambios] == [
        ("B", Valor.NO_CUMPLE, Valor.CUMPLE, Tendencia.MEJORA),
        ("C", Valor.CUMPLE, Valor.NO_CUMPLE, Tendencia.RETROCESO),
    ]


def test_sin_respuesta_puntua_como_no_cumple():
    cambios = comparar_respuestas({"A": "", "B": ""}, {"A": "P", "B": "NC"})
    assert [c.tendencia for c in cambios] == [Tendencia.MEJORA, Tendencia.CAMBIO]


def test_pasar_a_no_aplica_es_un_cambio_neutro():
    assert comparar_respuestas({"A": "C"}, {"A": "NA"})[0].tendencia is Tendencia.CAMBIO


def test_item_nuevo_en_la_posterior():
    cambio = comparar_respuestas({}, {"N": "C"})[0]
    assert (cambio.antes, cambio.despues, cambio.tendencia) == (None, Valor.CUMPLE, Tendencia.MEJORA)


def test_diferencia_en_puntos_y_conteo_de_tendencias():
    anterior = construir_indicador(Conteo(cumple=1, no_cumple=3))   # 25 %
    posterior = construir_indicador(Conteo(cumple=3, no_cumple=1))  # 75 %
    resultado = comparar(anterior, posterior, {"A": "NC", "B": "NC"}, {"A": "C", "B": "C"})
    assert resultado.diferencia_puntos == Decimal("50")
    assert resultado.cantidad(Tendencia.MEJORA) == 2


def test_sin_aplicables_no_tiene_diferencia():
    sin_aplicables = construir_indicador(Conteo(no_aplica=2))
    assert comparar(sin_aplicables, sin_aplicables, {}, {}).diferencia_puntos is None
