"""Textos y columnas comunes a todos los formatos, para que PDF y hoja de cálculo no se repitan."""
from .datos import BrechaReporte, FilaIndicador, ReporteEstado

TITULO = "Reporte de estado ISO"

COLUMNAS_NORMA = ["Norma", "Título", "Fecha", "Evaluador", "Ítems", "Brechas", "Cumplimiento", "Estado"]
COLUMNAS_APARTADO = ["Apartado", "Nombre", "Ítems", "Brechas", "Cumplimiento", "Estado"]
COLUMNAS_BRECHA = ["Ítem", "Enunciado", "Valor", "Acción de mejora"]


def datos_generales(reporte: ReporteEstado) -> list[tuple[str, str]]:
    return [
        ("Organización", reporte.organizacion),
        ("Personas", str(reporte.numero_personas)),
        ("Perfil objetivo", reporte.perfil_objetivo),
        ("Cumplimiento global", reporte.resumen.porcentaje),
        ("Estado global", reporte.resumen.estado),
        ("Fecha de generación", reporte.generado_el_texto),
        ("Responsable", reporte.generado_por),
    ]


def fila_norma(norma) -> list:
    r = norma.resumen
    return [r.codigo, r.nombre, norma.fecha, norma.evaluador, r.total, r.brechas, r.porcentaje, r.estado]


def fila_apartado(fila: FilaIndicador) -> list:
    return [fila.codigo, fila.nombre, fila.total, fila.brechas, fila.porcentaje, fila.estado]


def fila_brecha(brecha: BrechaReporte) -> list:
    return [brecha.codigo, brecha.enunciado, brecha.valor, brecha.accion_mejora or "Sin registrar"]
