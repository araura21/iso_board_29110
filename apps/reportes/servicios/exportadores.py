"""Registro de formatos de exportación.

Cada formato implementa la interfaz `Exportador`. Para añadir uno nuevo (por
ejemplo CSV) se crea su clase y se registra aquí, sin tocar vistas ni datos.
"""
from typing import Protocol

from .datos import ReporteEstado
from .pdf import ExportadorPdf
from .xlsx import ExportadorXlsx


class Exportador(Protocol):
    extension: str
    tipo_contenido: str

    def exportar(self, reporte: ReporteEstado) -> bytes: ...


class FormatoNoSoportado(KeyError):
    pass


EXPORTADORES: dict[str, Exportador] = {
    exportador.extension: exportador for exportador in (ExportadorPdf(), ExportadorXlsx())
}


def obtener_exportador(formato: str) -> Exportador:
    try:
        return EXPORTADORES[formato]
    except KeyError:
        raise FormatoNoSoportado(formato) from None
