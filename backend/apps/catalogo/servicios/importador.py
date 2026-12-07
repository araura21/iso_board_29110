"""Importador de contenido YAML (HU-08, ADR-003).

Reglas (docs/03-base-de-datos/carga-contenido.md):
- idempotente: actualiza por código y no duplica;
- rechaza códigos repetidos y campos obligatorios vacíos, sin escribir nada;
- no borra respuestas ni evaluaciones (nunca borra registros);
- solo toca las familias y normas presentes en los YAML;
- una norma vinculada que aún no existe no es error: se avisa y se vincula al reimportar
  cuando su YAML exista (las fichas se redactan en paralelo).

No conoce ningún código de la 29110: familia, tipos y perfiles salen del YAML.
"""
import datetime
from pathlib import Path

import yaml
from django.db import transaction

from ..models import Apartado, Familia, Item, Norma, Perfil, TipoDocumento

TIPOS_ACCESO = {"", *Norma.TipoAcceso.values}
TIPOS_APARTADO = set(Apartado.Tipo.values)


class ErrorDeContenido(Exception):
    """Contenido inválido. El mensaje lista todos los errores encontrados."""


def _texto(valor) -> str:
    return "" if valor is None else str(valor).strip()


def _lista(valor) -> list:
    if valor in (None, ""):
        return []
    return valor if isinstance(valor, list) else [valor]


def _archivos(rutas) -> list[Path]:
    archivos = []
    for ruta in map(Path, rutas):
        archivos += sorted(ruta.rglob("*.yaml")) if ruta.is_dir() else [ruta]
    return archivos


def _recorrer(apartados, padre=None):
    """Aplana el árbol de apartados en (apartado, código del padre)."""
    for apartado in _lista(apartados):
        yield apartado, padre
        yield from _recorrer(apartado.get("apartados"), _texto(apartado.get("codigo")))


def _validar(datos, origen: str) -> list[str]:
    if not isinstance(datos, dict) or not isinstance(datos.get("norma"), dict):
        return [f"{origen}: falta la sección 'norma'"]
    errores = []
    norma = datos["norma"]
    for campo, valor in (("familia", datos.get("familia")), ("norma.codigo", norma.get("codigo")),
                         ("norma.titulo", norma.get("titulo"))):
        if not _texto(valor):
            errores.append(f"{origen}: campo obligatorio vacío: {campo}")
    if _texto(norma.get("tipo_acceso")) not in TIPOS_ACCESO:
        errores.append(f"{origen}: tipo_acceso no válido: {norma.get('tipo_acceso')}")
    if norma.get("tipo_orden") is not None and not isinstance(norma["tipo_orden"], int):
        errores.append(f"{origen}: tipo_orden debe ser un número entero")
    enlace = _texto(norma.get("enlace_oficial"))
    if enlace and not enlace.startswith(("http://", "https://")):
        errores.append(f"{origen}: enlace_oficial debe empezar por http o https")
    fecha = norma.get("enlace_verificado_el")
    if fecha and not isinstance(fecha, datetime.date):
        try:
            datetime.date.fromisoformat(str(fecha))
        except ValueError:
            errores.append(f"{origen}: enlace_verificado_el no es una fecha AAAA-MM-DD")

    codigos_apartado, codigos_item = set(), set()
    for apartado, _ in _recorrer(datos.get("apartados")):
        codigo = _texto(apartado.get("codigo"))
        if not codigo:
            errores.append(f"{origen}: apartado sin código")
        elif codigo in codigos_apartado:
            errores.append(f"{origen}: apartado repetido: {codigo}")
        codigos_apartado.add(codigo)
        if apartado.get("tipo") and apartado["tipo"] not in TIPOS_APARTADO:
            errores.append(f"{origen}: tipo de apartado no válido en {codigo}: {apartado['tipo']}")
        for item in _lista(apartado.get("items")):
            codigo_item = _texto(item.get("codigo"))
            if not codigo_item:
                errores.append(f"{origen}: ítem sin código en {codigo}")
            elif codigo_item in codigos_item:
                errores.append(f"{origen}: ítem repetido: {codigo_item}")
            codigos_item.add(codigo_item)
            if not _texto(item.get("enunciado")):
                errores.append(f"{origen}: campo obligatorio vacío: enunciado de {codigo_item}")
    return errores


def _guardar_norma(datos) -> tuple[Norma, list[str]]:
    familia, _ = Familia.objects.get_or_create(nombre=_texto(datos["familia"]))
    n = datos["norma"]
    tipo = None
    if _texto(n.get("tipo")):
        clave = _texto(n["tipo"])
        # Nombre y orden del grupo solo se fijan al crearlo (tipo_nombre y tipo_orden son opcionales);
        # después se corrigen desde administración y el importador no los sobrescribe.
        tipo, _ = TipoDocumento.objects.get_or_create(
            familia=familia,
            clave=clave,
            defaults={
                "nombre": _texto(n.get("tipo_nombre")) or clave.replace("-", " ").capitalize(),
                "orden": n.get("tipo_orden") or 0,
            },
        )
    fecha = n.get("enlace_verificado_el")
    if fecha and not isinstance(fecha, datetime.date):
        fecha = datetime.date.fromisoformat(str(fecha))
    norma, _ = Norma.objects.update_or_create(
        familia=familia,
        codigo=_texto(n["codigo"]),
        defaults={
            "titulo": _texto(n["titulo"]),
            "edicion": _texto(n.get("edicion")),
            "tipo": tipo,
            "audiencia": _texto(n.get("audiencia")),
            "proposito": _texto(n.get("proposito")),
            "introduccion": _texto(n.get("introduccion")),
            "contenido_principal": _texto(n.get("contenido_principal")),
            "fuentes": "\n".join(_texto(f) for f in _lista(n.get("fuentes"))),
            "enlace_oficial": _texto(n.get("enlace_oficial")),
            "tipo_acceso": _texto(n.get("tipo_acceso")),
            "enlace_verificado_el": fecha or None,
        },
    )
    norma.perfiles.set(
        [Perfil.objects.get_or_create(familia=familia, nombre=_texto(p))[0] for p in _lista(n.get("perfiles"))]
    )

    apartados = {}
    for orden, (a, codigo_padre) in enumerate(_recorrer(datos.get("apartados"))):
        codigo = _texto(a["codigo"])
        apartados[codigo], _ = Apartado.objects.update_or_create(
            norma=norma,
            codigo=codigo,
            defaults={
                "padre": apartados.get(codigo_padre),
                "tipo": a.get("tipo") or Apartado.Tipo.SECCION,
                "nombre": _texto(a.get("nombre")),
                "orden": orden,
            },
        )
        for orden_item, i in enumerate(_lista(a.get("items"))):
            valores = {
                "apartado": apartados[codigo],
                "enunciado": _texto(i["enunciado"]),
                "producto_esperado": _texto(i.get("producto_esperado")),
                "rol_responsable": ", ".join(_texto(r) for r in _lista(i.get("roles"))),
                "orden": orden_item,
            }
            # El ítem es único por norma, no por apartado: puede moverse de apartado sin perder respuestas.
            item = Item.objects.filter(apartado__norma=norma, codigo=_texto(i["codigo"])).first()
            if item:
                for campo, valor in valores.items():
                    setattr(item, campo, valor)
                item.save()
            else:
                Item.objects.create(codigo=_texto(i["codigo"]), **valores)
    return norma, [_texto(c) for c in _lista(n.get("normas_vinculadas"))]


def importar(rutas) -> tuple[list[Norma], list[str]]:
    """Valida todos los archivos y, si no hay errores, los importa en una sola transacción.

    Devuelve las normas importadas y los avisos (vínculos a normas que todavía no existen).
    """
    leidos, errores, vistas = [], [], set()
    for archivo in _archivos(rutas):
        try:
            datos = yaml.safe_load(archivo.read_text(encoding="utf-8"))
        except yaml.YAMLError as error:
            errores.append(f"{archivo.name}: YAML mal formado: {error}")
            continue
        errores += _validar(datos, archivo.name)
        if isinstance(datos, dict) and isinstance(datos.get("norma"), dict):
            clave = (_texto(datos.get("familia")), _texto(datos["norma"].get("codigo")))
            if clave in vistas:
                errores.append(f"{archivo.name}: norma repetida en otro archivo: {clave[1]}")
            vistas.add(clave)
        leidos.append(datos)
    if errores:
        raise ErrorDeContenido("\n".join(errores))

    with transaction.atomic():
        guardadas = [_guardar_norma(datos) for datos in leidos]
        # Segunda pasada: las vinculadas pueden estar en archivos posteriores. La relación es
        # simétrica, así que primero se limpian todas y luego se agregan (un set() pisaría las anteriores).
        for norma, _ in guardadas:
            norma.normas_vinculadas.clear()
        avisos = []
        for norma, codigos in guardadas:
            vinculadas = list(Norma.objects.filter(familia=norma.familia, codigo__in=codigos))
            faltan = set(codigos) - {v.codigo for v in vinculadas}
            if faltan:
                avisos.append(f"{norma.codigo}: normas vinculadas aún no cargadas: {', '.join(sorted(faltan))}")
            norma.normas_vinculadas.add(*vinculadas)
    return [norma for norma, _ in guardadas], avisos
