"""HU-21 (PF-13): administración de familias, normas, apartados e ítems sin tocar código (RF-15, RN-04)."""
import pytest
from django.urls import reverse

from apps.catalogo.models import Apartado, Familia, Item, Norma, Perfil, TipoDocumento
from apps.cuentas.permisos import Rol
from apps.evaluaciones.models import Evaluacion, Organizacion

pytestmark = pytest.mark.django_db


def test_registrar_nueva_familia_completa_desde_admin_sin_tocar_codigo(client, administrador):
    """Criterio HU-21: una familia nueva (ISO/IEC 25010) se registra, consulta y evalúa sin cambiar código."""
    client.force_login(administrador)

    # 1. Alta de familia con tipo de documento y perfil en línea
    resp_fam = client.post(
        reverse("admin:catalogo_familia_add"),
        {
            "nombre": "ISO/IEC 25010",
            "descripcion": "Modelo de calidad de producto software.",
            "tipos_documento-TOTAL_FORMS": "1",
            "tipos_documento-INITIAL_FORMS": "0",
            "tipos_documento-MIN_NUM_FORMS": "0",
            "tipos_documento-MAX_NUM_FORMS": "1000",
            "tipos_documento-0-clave": "modelo",
            "tipos_documento-0-nombre": "Modelo de calidad",
            "tipos_documento-0-orden": "1",
            "perfiles-TOTAL_FORMS": "1",
            "perfiles-INITIAL_FORMS": "0",
            "perfiles-MIN_NUM_FORMS": "0",
            "perfiles-MAX_NUM_FORMS": "1000",
            "perfiles-0-nombre": "Producto web",
            "perfiles-0-orden": "1",
        },
    )
    assert resp_fam.status_code == 302
    nueva_familia = Familia.objects.get(nombre="ISO/IEC 25010")
    tipo = TipoDocumento.objects.get(familia=nueva_familia, clave="modelo")
    perfil = Perfil.objects.get(familia=nueva_familia, nombre="Producto web")

    # 2. Alta de norma con un apartado en línea
    resp_norma = client.post(
        reverse("admin:catalogo_norma_add"),
        {
            "familia": nueva_familia.pk,
            "codigo": "25010-2023",
            "titulo": "Modelo de calidad de producto",
            "edicion": "2023",
            "tipo": tipo.pk,
            "proposito": "Evaluar características de calidad del software.",
            "introduccion": "Paráfrasis propia del modelo de calidad.",
            "enlace_oficial": "https://www.iso.org/standard/78176.html",
            "tipo_acceso": Norma.TipoAcceso.PAGO,
            "activa": "on",
            "perfiles": [perfil.pk],
            "apartados-TOTAL_FORMS": "1",
            "apartados-INITIAL_FORMS": "0",
            "apartados-MIN_NUM_FORMS": "0",
            "apartados-MAX_NUM_FORMS": "1000",
            "apartados-0-codigo": "SEG",
            "apartados-0-nombre": "Seguridad",
            "apartados-0-tipo": Apartado.Tipo.SECCION,
            "apartados-0-orden": "1",
        },
    )
    assert resp_norma.status_code == 302
    norma = Norma.objects.get(familia=nueva_familia, codigo="25010-2023")
    apartado = Apartado.objects.get(norma=norma, codigo="SEG")

    # 3. Alta de ítem en el apartado
    resp_item = client.post(
        reverse("admin:catalogo_item_add"),
        {
            "apartado": apartado.pk,
            "codigo": "SEG.1",
            "enunciado": "Las contraseñas se almacenan cifradas con hash seguro.",
            "producto_esperado": "Informe de seguridad",
            "rol_responsable": "LT",
            "orden": "1",
            "activo": "on",
        },
    )
    assert resp_item.status_code == 302
    item = Item.objects.get(apartado=apartado, codigo="SEG.1")

    # 4. La familia nueva funciona de extremo a extremo: biblioteca, ficha, lista y evaluación
    bib = client.get(reverse("catalogo:biblioteca"), {"familia": nueva_familia.pk}).content.decode()
    assert "ISO/IEC 25010" in bib and "25010-2023" in bib
    assert client.get(reverse("catalogo:ficha", args=[norma.codigo])).status_code == 200
    assert "SEG.1" in client.get(reverse("evaluaciones:lista_verificacion", args=[norma.pk])).content.decode()

    org = Organizacion.objects.create(nombre="Equipo 25010", numero_personas=5, perfil_objetivo=perfil)
    marcar = client.post(
        reverse("evaluaciones:marcar_item", args=[norma.pk, item.pk]),
        {"organizacion": org.pk, "valor": "C"},
    )
    assert marcar.status_code == 302
    ev = Evaluacion.objects.get(organizacion=org, norma=norma)
    assert ev.porcentaje == 100


def test_protege_eliminacion_de_items_y_normas_con_historial_pero_permite_desactivar(
    client, administrador, crear_norma, crear_evaluacion
):
    norma = crear_norma("N-HIST", {"P1": 2})
    crear_evaluacion(norma, {"P1.1.1": "C"})
    item_usado = Item.objects.get(apartado__norma=norma, codigo="P1.1.1")
    item_libre = Item.objects.get(apartado__norma=norma, codigo="P1.1.2")

    client.force_login(administrador)
    # Ítem y norma con historial no se pueden eliminar (403)
    assert client.post(reverse("admin:catalogo_item_delete", args=[item_usado.pk]), {"post": "yes"}).status_code == 403
    assert client.post(reverse("admin:catalogo_norma_delete", args=[norma.pk]), {"post": "yes"}).status_code == 403

    # Pero un ítem sin respuestas sí puede eliminarse
    assert client.post(reverse("admin:catalogo_item_delete", args=[item_libre.pk]), {"post": "yes"}).status_code == 302
    assert not Item.objects.filter(pk=item_libre.pk).exists()

    # Y el ítem con historial puede desactivarse mediante acción de admin conservando el historial
    resp = client.post(
        reverse("admin:catalogo_item_changelist"),
        {"action": "desactivar_items", "_selected_action": [str(item_usado.pk)]},
    )
    assert resp.status_code == 302
    item_usado.refresh_from_db()
    assert not item_usado.activo


@pytest.mark.parametrize("rol", [Rol.EVALUADOR, Rol.CONSULTOR])
def test_solo_administrador_accede_al_catalogo_en_admin(client, crear_usuario, rol):
    client.force_login(crear_usuario(rol))
    for nombre in (
        "admin:catalogo_familia_changelist",
        "admin:catalogo_norma_changelist",
        "admin:catalogo_apartado_changelist",
        "admin:catalogo_item_changelist",
    ):
        resp = client.get(reverse(nombre))
        assert resp.status_code == 302 and reverse("admin:login") in resp.url
