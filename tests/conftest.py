"""Datos de prueba compartidos. Las normas son genéricas a propósito: la lógica no depende de la 29110."""
import datetime

import pytest

from apps.catalogo.models import Apartado, Familia, Item, Norma, Perfil
from apps.cuentas.permisos import Rol
from apps.evaluaciones.models import Evaluacion, Evidencia, Organizacion, Respuesta

CONTRASENA = "Clave-de-prueba-123"


@pytest.fixture
def familia(db):
    return Familia.objects.create(nombre="Familia de prueba")


@pytest.fixture
def perfil(familia):
    return Perfil.objects.create(familia=familia, nombre="Básico")


@pytest.fixture
def crear_usuario(db, django_user_model):
    def _crear(rol: Rol, username: str | None = None):
        username = username or rol.value
        return django_user_model.objects.create_user(
            username=username, email=f"{username}@ejemplo.test", password=CONTRASENA, rol=rol.value
        )

    return _crear


@pytest.fixture
def administrador(crear_usuario):
    return crear_usuario(Rol.ADMINISTRADOR)


@pytest.fixture
def evaluador(crear_usuario):
    return crear_usuario(Rol.EVALUADOR)


@pytest.fixture
def consultor(crear_usuario):
    return crear_usuario(Rol.CONSULTOR)


@pytest.fixture
def organizacion(perfil):
    return Organizacion.objects.create(nombre="Organización de prueba", numero_personas=8, perfil_objetivo=perfil)


@pytest.fixture
def crear_norma(familia):
    """Crea una norma con procesos → una actividad cada uno → ítems.

    `estructura` = {"P1": 3, "P2": 2} crea los ítems P1.1.1..P1.1.3 y P2.1.1..P2.1.2.
    Los ítems cuelgan de la actividad, no del proceso, para probar el agregado por raíz.
    """

    def _crear(codigo: str, estructura: dict[str, int]) -> Norma:
        norma = Norma.objects.create(familia=familia, codigo=codigo, titulo=f"Norma {codigo}")
        for orden, (proceso_codigo, cantidad) in enumerate(estructura.items()):
            proceso = Apartado.objects.create(
                norma=norma, codigo=proceso_codigo, nombre=f"Proceso {proceso_codigo}",
                tipo=Apartado.Tipo.PROCESO, orden=orden,
            )
            actividad = Apartado.objects.create(
                norma=norma, padre=proceso, codigo=f"{proceso_codigo}.1", nombre="Actividad",
                tipo=Apartado.Tipo.ACTIVIDAD,
            )
            for n in range(1, cantidad + 1):
                Item.objects.create(apartado=actividad, codigo=f"{proceso_codigo}.1.{n}", enunciado=f"Enunciado {n}", orden=n)
        return norma

    return _crear


@pytest.fixture
def crear_evaluacion(organizacion, evaluador):
    """Crea una evaluación con respuestas {código: valor} y evidencias en los códigos indicados."""

    def _crear(norma, valores: dict[str, str], fecha=datetime.date(2026, 12, 1), con_evidencia=(), **extra):
        evaluacion = Evaluacion.objects.create(
            organizacion=extra.get("organizacion", organizacion), norma=norma,
            evaluador=extra.get("evaluador", evaluador), fecha=fecha,
        )
        items = {i.codigo: i for i in Item.objects.filter(apartado__norma=norma)}
        for codigo, valor in valores.items():
            respuesta = Respuesta.objects.create(
                evaluacion=evaluacion, item=items[codigo], valor=valor,
                accion_mejora=extra.get("accion_mejora", ""),
            )
            if codigo in con_evidencia:
                Evidencia.objects.create(respuesta=respuesta, tipo=Evidencia.Tipo.ENLACE, ruta="https://ejemplo.test/e")
        evaluacion.refresh_from_db()
        return evaluacion

    return _crear
