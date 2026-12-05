"""HU-15 y HU-16: casos PU-01 a PU-12 del plan de pruebas y casos límite de RN-02."""
from decimal import Decimal

import pytest

from apps.evaluaciones.servicios.calculo import Conteo, calcular_cumplimiento, contar, formatear_porcentaje, sumar
from apps.evaluaciones.servicios.dominio import Estado
from apps.evaluaciones.servicios.estado import determinar_estado
from apps.evaluaciones.servicios.indicadores import construir_indicador

# (id, C, P, NC, NA, sin respuesta, % esperado, estado esperado). PU-05 y PU-08 con evidencias.
CASOS_PLAN = [
    ("PU-01", 0, 0, 0, 0, 10, Decimal("0"), Estado.NO_INICIADO),
    ("PU-02", 1, 0, 9, 0, 0, Decimal("10"), Estado.EN_INICIO),
    ("PU-03", 3, 2, 5, 0, 0, Decimal("40"), Estado.EN_PROGRESO),
    ("PU-04", 7, 2, 1, 0, 0, Decimal("80"), Estado.CASI_CONFORME),
    ("PU-05", 10, 0, 0, 0, 0, Decimal("100"), Estado.CONFORME),
    ("PU-06", 0, 0, 10, 0, 0, Decimal("0"), Estado.EN_INICIO),
    ("PU-07", 4, 1, 3, 2, 0, Decimal("56.25"), Estado.EN_PROGRESO),
    ("PU-08", 8, 0, 0, 2, 0, Decimal("100"), Estado.CONFORME),
    ("PU-09", 79, 1, 120, 0, 0, Decimal("39.75"), Estado.EN_INICIO),
    ("PU-10", 199, 1, 0, 0, 0, Decimal("99.75"), Estado.CASI_CONFORME),
    ("PU-11", 0, 0, 0, 10, 0, None, Estado.SIN_APLICABLES),
    ("PU-12", 5, 0, 0, 0, 5, Decimal("50"), Estado.EN_PROGRESO),
]


@pytest.mark.parametrize(
    "caso, c, p, nc, na, vacio, porcentaje, estado", CASOS_PLAN, ids=[caso[0] for caso in CASOS_PLAN]
)
def test_casos_del_plan(caso, c, p, nc, na, vacio, porcentaje, estado):
    conteo = Conteo(cumple=c, parcial=p, no_cumple=nc, no_aplica=na, sin_respuesta=vacio)
    assert calcular_cumplimiento(conteo) == porcentaje
    assert determinar_estado(conteo, evidencias_completas=True) is estado


@pytest.mark.parametrize("conteo", [Conteo(cumple=10), Conteo(cumple=8, no_aplica=2)], ids=["PU-05", "PU-08"])
def test_cien_por_ciento_sin_evidencia_es_casi_conforme(conteo):
    assert determinar_estado(conteo, evidencias_completas=False) is Estado.CASI_CONFORME


def test_sin_respuesta_cuenta_en_el_total_y_no_suma():
    assert calcular_cumplimiento(Conteo(cumple=1, sin_respuesta=3)) == Decimal("25")


def test_mayor_que_cero_y_menor_que_uno_es_en_inicio():
    conteo = Conteo(parcial=1, no_cumple=99)  # 0,5 %
    assert calcular_cumplimiento(conteo) == Decimal("0.5")
    assert determinar_estado(conteo) is Estado.EN_INICIO


def test_norma_sin_items_no_esta_iniciada():
    assert calcular_cumplimiento(Conteo()) is None
    assert determinar_estado(Conteo()) is Estado.NO_INICIADO


def test_comparacion_sin_redondear_justo_antes_de_cada_umbral():
    # 79,9 %: 799 C y 201 NC sobre 1000 ítems → En progreso, no Casi conforme.
    assert determinar_estado(Conteo(cumple=799, no_cumple=201)) is Estado.EN_PROGRESO


@pytest.mark.parametrize(
    "porcentaje, texto",
    [
        (Decimal("39.75"), "39,7 %"),
        (Decimal("99.75"), "99,7 %"),
        (Decimal("56.25"), "56,2 %"),
        (Decimal("100"), "100,0 %"),
        (Decimal("0"), "0,0 %"),
        (None, "Sin ítems aplicables"),
    ],
)
def test_formato_trunca_a_un_decimal(porcentaje, texto):
    assert formatear_porcentaje(porcentaje) == texto


def test_contar_trata_vacio_y_none_como_sin_respuesta():
    assert contar(["C", "P", "NC", "NA", "", None, "C"]) == Conteo(
        cumple=2, parcial=1, no_cumple=1, no_aplica=1, sin_respuesta=2
    )


def test_los_conteos_se_suman_para_agregar():
    total = sumar([Conteo(cumple=1, no_aplica=1), Conteo(parcial=2, sin_respuesta=1)])
    assert total == Conteo(cumple=1, parcial=2, no_aplica=1, sin_respuesta=1)
    assert (total.total, total.aplicables, total.respondidos, total.brechas) == (5, 4, 4, 2)


def test_indicador_reune_porcentaje_y_estado():
    indicador = construir_indicador(Conteo(cumple=3, parcial=2, no_cumple=5))
    assert indicador.porcentaje_texto == "40,0 %"
    assert indicador.estado is Estado.EN_PROGRESO
    assert indicador.porcentaje_grafico == 40.0
