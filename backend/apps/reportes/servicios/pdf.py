"""Exportación del reporte de estado a PDF con ReportLab."""
from io import BytesIO
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

from . import encabezados as enc
from .datos import ReporteEstado

ESTILOS = getSampleStyleSheet()
ESTILO_TABLA = TableStyle([
    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#212529")),
    ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
    ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
    ("FONTSIZE", (0, 0), (-1, -1), 8),
    ("GRID", (0, 0), (-1, -1), 0.25, colors.grey),
    ("VALIGN", (0, 0), (-1, -1), "TOP"),
])


def _parrafo(texto) -> Paragraph:
    """Celda con ajuste de línea; se escapa el texto porque Paragraph interpreta marcado."""
    return Paragraph(escape(str(texto)), ESTILOS["BodyText"])


def _tabla(columnas: list[str], filas: list[list]) -> Table:
    datos = [columnas] + [[_parrafo(celda) for celda in fila] for fila in filas]
    tabla = Table(datos, repeatRows=1)
    tabla.setStyle(ESTILO_TABLA)
    return tabla


class ExportadorPdf:
    extension = "pdf"
    tipo_contenido = "application/pdf"

    def exportar(self, reporte: ReporteEstado) -> bytes:
        salida = BytesIO()
        documento = SimpleDocTemplate(
            salida, pagesize=landscape(A4), title=f"{enc.TITULO} · {reporte.organizacion}",
            author=reporte.generado_por, leftMargin=1.5 * cm, rightMargin=1.5 * cm,
        )
        elementos = [Paragraph(enc.TITULO, ESTILOS["Title"])]
        elementos += [_parrafo(f"{etiqueta}: {valor}") for etiqueta, valor in enc.datos_generales(reporte)]
        elementos += [Spacer(1, 0.4 * cm), Paragraph("Estado por norma", ESTILOS["Heading2"])]

        if reporte.normas:
            elementos.append(_tabla(enc.COLUMNAS_NORMA, [enc.fila_norma(n) for n in reporte.normas]))
        else:
            elementos.append(_parrafo("La organización aún no tiene evaluaciones."))

        for norma in reporte.normas:
            elementos += [Spacer(1, 0.4 * cm), Paragraph(escape(f"{norma.resumen.codigo} {norma.resumen.nombre}"), ESTILOS["Heading3"])]
            if norma.apartados:
                elementos.append(_tabla(enc.COLUMNAS_APARTADO, [enc.fila_apartado(a) for a in norma.apartados]))
            if norma.brechas:
                elementos += [Spacer(1, 0.2 * cm), _parrafo("Brechas y acciones de mejora")]
                elementos.append(_tabla(enc.COLUMNAS_BRECHA, [enc.fila_brecha(b) for b in norma.brechas]))

        documento.build(elementos)
        return salida.getvalue()
