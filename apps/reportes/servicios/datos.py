"""Contenido del reporte de estado de una organización (RF-13, HU-20).

Reúne en un objeto de solo texto lo que cualquier formato debe mostrar: estado
por norma, fecha y responsable. Los exportadores no consultan la base ni
calculan; solo dibujan este objeto.
"""
from dataclasses import dataclass
from datetime import datetime

from django.utils import timezone

from apps.evaluaciones.models import Organizacion
from apps.evaluaciones.servicios.dominio import etiqueta_valor, Valor
from apps.evaluaciones.servicios.indicadores import Indicador
from apps.evaluaciones.servicios.resultados import brechas
from apps.evaluaciones.servicios.tablero import FilaNorma, resumen_organizacion


@dataclass(frozen=True)
class FilaIndicador:
    """Fila genérica: un código, un nombre y su indicador ya formateado."""

    codigo: str
    nombre: str
    porcentaje: str
    estado: str
    total: int
    brechas: int

    @classmethod
    def desde(cls, codigo: str, nombre: str, indicador: Indicador) -> "FilaIndicador":
        return cls(codigo, nombre, indicador.porcentaje_texto, indicador.estado.etiqueta,
                   indicador.conteo.total, indicador.conteo.brechas)


@dataclass(frozen=True)
class BrechaReporte:
    codigo: str
    enunciado: str
    valor: str
    accion_mejora: str


@dataclass(frozen=True)
class NormaReporte:
    resumen: FilaIndicador
    fecha: str
    evaluador: str
    apartados: list[FilaIndicador]
    brechas: list[BrechaReporte]


@dataclass(frozen=True)
class ReporteEstado:
    organizacion: str
    numero_personas: int
    perfil_objetivo: str
    generado_el: datetime
    generado_por: str
    resumen: FilaIndicador
    normas: list[NormaReporte]

    @property
    def generado_el_texto(self) -> str:
        return f"{timezone.localtime(self.generado_el):%d/%m/%Y %H:%M}"


def _norma_reporte(fila: FilaNorma) -> NormaReporte:
    evaluacion = fila.evaluacion
    return NormaReporte(
        resumen=FilaIndicador.desde(evaluacion.norma.codigo, evaluacion.norma.titulo, fila.indicador),
        fecha=f"{evaluacion.fecha:%d/%m/%Y}",
        evaluador=evaluacion.evaluador.nombre_visible,
        apartados=[
            FilaIndicador.desde(r.apartado.codigo, r.apartado.nombre, r.indicador)
            for r in fila.resultado.por_apartado_raiz()
        ],
        brechas=[
            BrechaReporte(r.item.codigo, r.item.enunciado, etiqueta_valor(Valor.desde(r.valor)), r.accion_mejora)
            for r in brechas(evaluacion)
        ],
    )


def construir_reporte(organizacion: Organizacion, generado_por: str) -> ReporteEstado:
    resumen = resumen_organizacion(organizacion)
    return ReporteEstado(
        organizacion=organizacion.nombre,
        numero_personas=organizacion.numero_personas,
        perfil_objetivo=str(organizacion.perfil_objetivo),
        generado_el=timezone.now(),
        generado_por=generado_por,
        resumen=FilaIndicador.desde("", "Organización", resumen.indicador),
        normas=[_norma_reporte(fila) for fila in resumen.filas],
    )
