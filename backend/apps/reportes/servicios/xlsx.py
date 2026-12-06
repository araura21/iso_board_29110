"""Exportación del reporte de estado a hoja de cálculo con openpyxl."""
from io import BytesIO

from openpyxl import Workbook
from openpyxl.styles import Font
from openpyxl.utils import get_column_letter

from . import encabezados as enc
from .datos import ReporteEstado

NEGRITA = Font(bold=True)


def _agregar_tabla(hoja, columnas: list[str], filas: list[list]) -> None:
    hoja.append(columnas)
    for celda in hoja[hoja.max_row]:
        celda.font = NEGRITA
    for fila in filas:
        hoja.append(fila)


def _ajustar_anchos(hoja) -> None:
    for indice, columna in enumerate(hoja.columns, start=1):
        largo = max(len(str(c.value)) if c.value is not None else 0 for c in columna)
        hoja.column_dimensions[get_column_letter(indice)].width = min(max(largo + 2, 10), 70)


class ExportadorXlsx:
    extension = "xlsx"
    tipo_contenido = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"

    def exportar(self, reporte: ReporteEstado) -> bytes:
        libro = Workbook()
        resumen = libro.active
        resumen.title = "Resumen"
        resumen.append([enc.TITULO])
        resumen["A1"].font = Font(bold=True, size=14)
        for etiqueta, valor in enc.datos_generales(reporte):
            resumen.append([etiqueta, valor])
        resumen.append([])
        _agregar_tabla(resumen, enc.COLUMNAS_NORMA, [enc.fila_norma(n) for n in reporte.normas])
        _ajustar_anchos(resumen)

        procesos = libro.create_sheet("Procesos")
        _agregar_tabla(
            procesos,
            ["Norma", *enc.COLUMNAS_APARTADO],
            [[n.resumen.codigo, *enc.fila_apartado(a)] for n in reporte.normas for a in n.apartados],
        )
        _ajustar_anchos(procesos)

        hoja_brechas = libro.create_sheet("Brechas")
        _agregar_tabla(
            hoja_brechas,
            ["Norma", *enc.COLUMNAS_BRECHA],
            [[n.resumen.codigo, *enc.fila_brecha(b)] for n in reporte.normas for b in n.brechas],
        )
        _ajustar_anchos(hoja_brechas)

        salida = BytesIO()
        libro.save(salida)
        return salida.getvalue()
