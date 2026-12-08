"""HU-08: importador de contenido YAML (reglas en docs/03-base-de-datos/carga-contenido.md)."""
from pathlib import Path

import pytest
from django.conf import settings
from django.core.management import call_command

from apps.catalogo.models import Apartado, Familia, Item, Norma
from apps.catalogo.servicios.importador import ErrorDeContenido, importar
from apps.evaluaciones.models import Evaluacion, Respuesta

YAML_BASE = """
familia: Familia YAML
norma:
  codigo: N-1
  titulo: Norma uno
  edicion: "2020"
  tipo: guias
  perfiles: [Básico]
  fuentes: ["Fuente A", "Fuente B"]
  normas_vinculadas: []
  enlace_oficial: "https://ejemplo.test/n1"
  tipo_acceso: gratuito
  enlace_verificado_el: 2026-12-01
apartados:
  - codigo: P1
    nombre: Proceso uno
    tipo: proceso
    apartados:
      - codigo: P1.1
        nombre: Actividad uno
        tipo: actividad
        items:
          - codigo: P1.1.1
            enunciado: Primer ítem.
            producto_esperado: Producto
            roles: [GP, LT]
          - codigo: P1.1.2
            enunciado: Segundo ítem.
"""


def escribir(carpeta: Path, nombre: str, texto: str) -> Path:
    ruta = carpeta / nombre
    ruta.write_text(texto, encoding="utf-8")
    return ruta


@pytest.mark.django_db
def test_importa_norma_apartados_e_items(tmp_path):
    escribir(tmp_path, "n1.yaml", YAML_BASE)
    importar([tmp_path])

    norma = Norma.objects.get(codigo="N-1")
    assert norma.familia.nombre == "Familia YAML"
    assert norma.tipo.clave == "guias" and norma.tipo.nombre == "Guias"
    assert [p.nombre for p in norma.perfiles.all()] == ["Básico"]
    assert norma.fuentes == "Fuente A\nFuente B"
    assert str(norma.enlace_verificado_el) == "2026-12-01"
    actividad = Apartado.objects.get(norma=norma, codigo="P1.1")
    assert actividad.padre.codigo == "P1" and actividad.tipo == "actividad"
    item = Item.objects.get(codigo="P1.1.1")
    assert item.apartado == actividad and item.rol_responsable == "GP, LT"


@pytest.mark.django_db
def test_tipo_nombre_y_orden_solo_al_crear_el_grupo(tmp_path):
    con_nombre = YAML_BASE.replace("tipo: guias", "tipo: guias\n  tipo_nombre: Guías\n  tipo_orden: 4")
    escribir(tmp_path, "n1.yaml", con_nombre)
    importar([tmp_path])
    tipo = Norma.objects.get(codigo="N-1").tipo
    assert (tipo.nombre, tipo.orden) == ("Guías", 4)

    tipo.nombre = "Guías de aplicación"  # corregido desde administración
    tipo.save()
    importar([tmp_path])
    tipo.refresh_from_db()
    assert tipo.nombre == "Guías de aplicación"


@pytest.mark.django_db
def test_reimportar_actualiza_sin_duplicar_ni_borrar_respuestas(tmp_path, organizacion, evaluador):
    escribir(tmp_path, "n1.yaml", YAML_BASE)
    importar([tmp_path])
    item = Item.objects.get(codigo="P1.1.1")
    evaluacion = Evaluacion.objects.create(organizacion=organizacion, norma=item.apartado.norma, evaluador=evaluador)
    Respuesta.objects.create(evaluacion=evaluacion, item=item, valor="C")

    escribir(tmp_path, "n1.yaml", YAML_BASE.replace("Primer ítem.", "Primer ítem corregido."))
    importar([tmp_path])

    assert Norma.objects.count() == 1
    assert Apartado.objects.count() == 2
    assert Item.objects.count() == 2
    item.refresh_from_db()
    assert item.enunciado == "Primer ítem corregido."
    assert Respuesta.objects.filter(item=item, valor="C").exists()


@pytest.mark.django_db
def test_no_toca_familias_creadas_desde_administracion(tmp_path):
    otra = Familia.objects.create(nombre="ISO 9001")
    Norma.objects.create(familia=otra, codigo="N-1", titulo="Norma de otra familia")
    escribir(tmp_path, "n1.yaml", YAML_BASE)
    importar([tmp_path])
    assert Norma.objects.get(familia=otra).titulo == "Norma de otra familia"


@pytest.mark.django_db
def test_vincula_normas_entre_archivos(tmp_path):
    escribir(tmp_path, "n1.yaml", YAML_BASE.replace("normas_vinculadas: []", "normas_vinculadas: [N-2]"))
    escribir(tmp_path, "n2.yaml", "familia: Familia YAML\nnorma:\n  codigo: N-2\n  titulo: Norma dos\n")
    importar([tmp_path])
    assert [n.codigo for n in Norma.objects.get(codigo="N-1").normas_vinculadas.all()] == ["N-2"]


@pytest.mark.django_db
@pytest.mark.parametrize(
    "cambio, mensaje",
    [
        (("codigo: P1.1.2", "codigo: P1.1.1"), "ítem repetido"),
        (("enunciado: Segundo ítem.", "enunciado: \"\""), "enunciado"),
        (("titulo: Norma uno", "titulo: \"\""), "norma.titulo"),
        (("tipo_acceso: gratuito", "tipo_acceso: libre"), "tipo_acceso"),
        (("https://ejemplo.test/n1", "ftp://ejemplo.test/n1"), "enlace_oficial"),
        (("tipo: guias", "tipo: guias\n  tipo_orden: primero"), "tipo_orden"),
    ],
)
def test_rechaza_contenido_invalido_sin_escribir_nada(tmp_path, cambio, mensaje):
    escribir(tmp_path, "n1.yaml", YAML_BASE.replace(*cambio))
    with pytest.raises(ErrorDeContenido, match=mensaje):
        importar([tmp_path])
    assert not Norma.objects.exists()


@pytest.mark.django_db
def test_vinculada_inexistente_avisa_y_se_vincula_al_reimportar(tmp_path):
    escribir(tmp_path, "n1.yaml", YAML_BASE.replace("normas_vinculadas: []", "normas_vinculadas: [N-2]"))
    normas, avisos = importar([tmp_path])
    assert [n.codigo for n in normas] == ["N-1"]
    assert avisos == ["N-1: normas vinculadas aún no cargadas: N-2"]
    assert not Norma.objects.get(codigo="N-1").normas_vinculadas.exists()

    escribir(tmp_path, "n2.yaml", "familia: Familia YAML\nnorma:\n  codigo: N-2\n  titulo: Norma dos\n")
    _, avisos = importar([tmp_path])
    assert avisos == []
    assert [n.codigo for n in Norma.objects.get(codigo="N-1").normas_vinculadas.all()] == ["N-2"]


@pytest.mark.django_db
def test_rechaza_norma_repetida_en_dos_archivos(tmp_path):
    escribir(tmp_path, "a.yaml", YAML_BASE)
    escribir(tmp_path, "b.yaml", YAML_BASE)
    with pytest.raises(ErrorDeContenido, match="norma repetida"):
        importar([tmp_path])


@pytest.mark.django_db
def test_comando_importa_el_contenido_real_del_repositorio():
    call_command("importar_contenido")
    call_command("importar_contenido")  # idempotente
    carpeta = settings.BASE_DIR.parent / "contenido"
    assert Norma.objects.count() == len(list(carpeta.rglob("*.yaml")))
    assert Item.objects.filter(codigo="PM.01.01", apartado__norma__codigo="29110-5-1-2").count() == 1
