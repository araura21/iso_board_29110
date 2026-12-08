# Matriz de trazabilidad

Las columnas de diseño y código se completan durante la construcción. El Perfil Básico pide esta matriz (ítem IS.3).

"En revisión" significa código y pruebas en la rama del responsable, pendiente del pull request revisado por otro integrante. Las pruebas automatizadas de cada componente están en `backend/tests/` (PU-01 a PU-12 en `backend/tests/unitarias/test_calculo_estado.py`).

| Requisito | Módulo | Historias | Prueba | Componente (código) | Estado |
|---|---|---|---|---|---|
| RF-01 | M1 | HU-04 | PF-01 / `test_catalogo.py` | `backend/apps/catalogo/views.py`, `frontend/templates/catalogo/biblioteca.html` | En revisión (PR #I3) |
| RF-02 | M2 | HU-08, HU-09 | PF-02 / `test_catalogo.py`, `test_importador.py` | Importador (HU-08): `backend/apps/catalogo/servicios/importador.py`, comando `importar_contenido`; ficha (HU-09): `backend/apps/catalogo/views.py`, `frontend/templates/catalogo/ficha.html` | HU-08 y HU-09 en revisión |
| RF-03 | M1 | HU-07 | PF-03 / `test_catalogo.py` | `backend/apps/catalogo/views.py`, `frontend/templates/catalogo/mapa.html` | En revisión (PR #I3) |
| RF-04 | M3 | HU-10 | PF-04 / `test_catalogo.py` | `frontend/templates/catalogo/ficha.html` | En revisión (PR #I3) |
| RF-05 | M4 | HU-11 | PF-05 | `backend/apps/evaluaciones/forms.py` (`OrganizacionForm`), `views.py` (`registrar_organizacion`), `frontend/templates/evaluaciones/organizacion_form.html`; pruebas en `backend/tests/integracion/test_organizaciones.py` | En revisión |
| RF-06 | M4 | HU-12 | PF-06 | `backend/apps/catalogo/servicios/lista.py` (`arbol_lista`), `backend/apps/evaluaciones/views.py` (`listas`, `lista_verificacion`), `frontend/templates/evaluaciones/lista_verificacion.html`, `_nodos_lista.html`; pruebas en `backend/tests/integracion/test_lista_verificacion.py` | En revisión |
| RF-07 | M4 | HU-13 | PF-07 | | Pendiente |
| RF-08 | M4 | HU-14 | PF-08 | | Pendiente |
| RF-09 | M5 | HU-15 | PU-01 a PU-12 | `backend/apps/evaluaciones/servicios/calculo.py`, `resultados.py` | En revisión |
| RF-10 | M5 | HU-16 | PU-01 a PU-12 | `backend/apps/evaluaciones/servicios/estado.py`, `indicadores.py` | En revisión |
| RF-11 | M5 | HU-17 | PF-09 | `backend/apps/evaluaciones/servicios/tablero.py`, `views.py`, `frontend/templates/evaluaciones/` | En revisión |
| RF-12 | M5 | HU-18 | PF-10 | `backend/apps/evaluaciones/servicios/resultados.py` (`brechas`), `views.py` (`brechas_evaluacion`), `frontend/templates/evaluaciones/brechas.html`; pruebas en `backend/tests/integracion/test_brechas.py` | En revisión |
| RF-13 | M6 | HU-20 | PF-11 | `backend/apps/reportes/servicios/` (`datos.py`, `pdf.py`, `xlsx.py`), `backend/apps/reportes/views.py` | En revisión |
| RF-14 | M5 | HU-19 | PF-12 | `backend/apps/evaluaciones/servicios/historial.py`, `comparacion.py` | En revisión |
| RF-15 | M7 | HU-21, HU-22 | PF-13 | Usuarios y roles (HU-22): `backend/apps/cuentas/admin.py` (`UsuarioAdmin`), `models.py` (`Usuario.save`, `has_perm`); pruebas en `backend/tests/integracion/test_administracion.py` | HU-22 en revisión; HU-21 pendiente |
| RNF-01 | M4 | HU-13 | PNF-01 | | Pendiente |
| RNF-02 | E0 | HU-02 | PNF-02 | | Pendiente |
| RNF-03 | E0 | HU-03 | PNF-03 | `backend/apps/cuentas/` (`models.py`, `permisos.py`, `decoradores.py`) | En revisión |
| RNF-04 | Todos | HU-24 | PNF-04 | | Pendiente |
| RNF-05 | E0 | HU-01 | PNF-05 | | Pendiente |
| RNF-06 | Cierre | HU-25 | PNF-06 | `docs/09-entrega/manual-tecnico.md`; instalación limpia desde GitHub probada el 2026-12-07 en el equipo de I1 (migrate, importar_contenido, createsuperuser, runserver y 128 pruebas en verde) | En revisión; falta probar en otro equipo |
| RNF-07 | Todos | HU-24 | PNF-07 | | Pendiente |

## Trazabilidad de funciones mínimas de M1 sin código RF

Estas funciones adicionales de M1 se especifican en [requisitos funcionales](funcionales.md). HU-07 está asociada a RF-03 en la matriz anterior.

| Función | Historia | Prueba | Componente (código) | Estado |
|---|---|---|---|---|
| Índice general y navegación anterior/siguiente | HU-05 | `test_catalogo.py` / `test_guia_muestra_indice_y_navegacion` | `backend/apps/catalogo/views.py`, `frontend/templates/catalogo/guia.html` | En revisión (PR #I3) |
| Búsqueda por código, título e introducción | HU-06 | `test_catalogo.py` / `test_busqueda_encuentra_por_codigo_titulo_o_introduccion`, `test_busqueda_sin_resultados_muestra_mensaje` | `backend/apps/catalogo/views.py`, `frontend/templates/catalogo/buscar.html` | En revisión (PR #I3) |

