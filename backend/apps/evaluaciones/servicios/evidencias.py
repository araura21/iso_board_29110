"""Gestión y validación de evidencias y metadatos de respuesta (HU-14, RF-08).

Reglas de seguridad y dominio:
- Un ítem admite varias evidencias, tanto archivos como enlaces.
- Archivos: se valida extensión permitida y tamaño máximo (10 MB) antes de guardar en MEDIA_ROOT.
- Enlaces: solo esquemas http o https con host válido.
- Ninguna operación de escritura se permite sobre una evaluación cerrada.
- La lectura/descarga de archivos comprueba que la ruta resuelta permanezca dentro de MEDIA_ROOT.
"""
import datetime
from pathlib import Path
from urllib.parse import urlparse

from django.conf import settings
from django.core.files.storage import FileSystemStorage

from apps.catalogo.models import Item

from ..models import Evaluacion, Evidencia, Respuesta
from .captura import EvaluacionCerradaError, ItemInvalidoError

TAMANO_MAXIMO_MB = 10
TAMANO_MAXIMO_BYTES = TAMANO_MAXIMO_MB * 1024 * 1024

EXTENSIONES_PERMITIDAS: frozenset[str] = frozenset({
    ".pdf",
    ".png",
    ".jpg",
    ".jpeg",
    ".webp",
    ".doc",
    ".docx",
    ".xls",
    ".xlsx",
    ".csv",
    ".txt",
    ".md",
    ".zip",
})


class ErrorDeEvidencia(Exception):
    """Error de validación al adjuntar un archivo o enlace de evidencia."""


def validar_enlace(url: str) -> str:
    """Valida que el enlace use esquema http o https y tenga un host válido."""
    limpia = (url or "").strip()
    if not limpia:
        raise ErrorDeEvidencia("Ingrese una URL válida.")
    partes = urlparse(limpia)
    if partes.scheme not in ("http", "https") or not partes.netloc:
        raise ErrorDeEvidencia("El enlace debe comenzar con http:// o https:// e incluir un dominio válido.")
    if len(limpia) > 500:
        raise ErrorDeEvidencia("El enlace excede la longitud máxima de 500 caracteres.")
    return limpia


def validar_archivo(archivo) -> str:
    """Valida nombre, extensión permitida y tamaño del archivo subido. Devuelve la extensión."""
    if archivo is None or not getattr(archivo, "name", ""):
        raise ErrorDeEvidencia("Seleccione un archivo para adjuntar.")
    extension = Path(archivo.name).suffix.lower()
    if extension not in EXTENSIONES_PERMITIDAS:
        permitidas = ", ".join(sorted(EXTENSIONES_PERMITIDAS))
        raise ErrorDeEvidencia(f"Extensión «{extension or 'sin extensión'}» no permitida. Formatos aceptados: {permitidas}.")
    tamano = getattr(archivo, "size", 0) or 0
    if tamano <= 0:
        raise ErrorDeEvidencia("El archivo está vacío.")
    if tamano > TAMANO_MAXIMO_BYTES:
        raise ErrorDeEvidencia(f"El archivo supera el tamaño máximo permitido de {TAMANO_MAXIMO_MB} MB.")
    return extension


def _validar_contexto_editable(evaluacion: Evaluacion, item: Item) -> None:
    if evaluacion.cerrada:
        raise EvaluacionCerradaError("La evaluación está cerrada y no admite cambios.")
    if item.apartado.norma_id != evaluacion.norma_id:
        raise ItemInvalidoError("El ítem no pertenece a la norma de esta evaluación.")


def _almacen_evidencias() -> FileSystemStorage:
    media_root = Path(settings.MEDIA_ROOT)
    media_root.mkdir(parents=True, exist_ok=True)
    return FileSystemStorage(location=str(media_root))


def guardar_detalle_respuesta(
    evaluacion: Evaluacion,
    item: Item,
    observacion: str = "",
    responsable: str = "",
    fecha: datetime.date | None = None,
) -> Respuesta:
    """Actualiza observación, responsable y fecha de un ítem sin alterar su valor ni brechas."""
    _validar_contexto_editable(evaluacion, item)
    respuesta, _ = Respuesta.objects.update_or_create(
        evaluacion=evaluacion,
        item=item,
        defaults={
            "observacion": (observacion or "").strip(),
            "responsable": (responsable or "").strip(),
            "fecha": fecha,
        },
    )
    return respuesta


def adjuntar_evidencia_enlace(
    evaluacion: Evaluacion,
    item: Item,
    url: str,
    descripcion: str = "",
) -> Evidencia:
    """Adjunta una evidencia de tipo enlace http/https a la respuesta del ítem."""
    _validar_contexto_editable(evaluacion, item)
    url_valida = validar_enlace(url)
    respuesta, _ = Respuesta.objects.get_or_create(evaluacion=evaluacion, item=item)
    return Evidencia.objects.create(
        respuesta=respuesta,
        tipo=Evidencia.Tipo.ENLACE,
        ruta=url_valida,
        descripcion=(descripcion or "").strip()[:300],
    )


def adjuntar_evidencia_archivo(
    evaluacion: Evaluacion,
    item: Item,
    archivo,
    descripcion: str = "",
) -> Evidencia:
    """Valida y guarda un archivo en MEDIA_ROOT y registra su Evidencia asociada."""
    _validar_contexto_editable(evaluacion, item)
    validar_archivo(archivo)
    almacen = _almacen_evidencias()
    nombre_limpio = Path(archivo.name).name
    ruta_relativa = almacen.save(f"evidencias/evaluacion_{evaluacion.pk}/{nombre_limpio}", archivo)
    respuesta, _ = Respuesta.objects.get_or_create(evaluacion=evaluacion, item=item)
    return Evidencia.objects.create(
        respuesta=respuesta,
        tipo=Evidencia.Tipo.ARCHIVO,
        ruta=ruta_relativa,
        descripcion=(descripcion or nombre_limpio).strip()[:300],
    )


def eliminar_evidencia(evidencia: Evidencia) -> None:
    """Elimina la evidencia (y su archivo en disco si corresponde) en una evaluación abierta."""
    if evidencia.respuesta.evaluacion.cerrada:
        raise EvaluacionCerradaError("La evaluación está cerrada y no admite eliminar evidencias.")
    es_archivo = evidencia.tipo == Evidencia.Tipo.ARCHIVO
    ruta_relativa = evidencia.ruta
    evidencia.delete()
    if es_archivo and ruta_relativa:
        ruta_absoluta = ruta_archivo_segura(ruta_relativa)
        if ruta_absoluta and ruta_absoluta.is_file():
            ruta_absoluta.unlink()


def ruta_archivo_segura(ruta_relativa: str) -> Path | None:
    """Resuelve la ruta absoluta dentro de MEDIA_ROOT evitando salidas de directorio."""
    if not ruta_relativa:
        return None
    raiz = Path(settings.MEDIA_ROOT).resolve()
    candidata = (raiz / ruta_relativa).resolve()
    try:
        candidata.relative_to(raiz)
    except ValueError:
        return None
    return candidata
