# Matriz de trazabilidad

Las columnas de diseño y código se completan durante la construcción. El Perfil Básico pide esta matriz (ítem IS.3).

"En revisión" significa código y pruebas en la rama del responsable, pendiente del pull request revisado por otro integrante. "Integrado en `main`" significa que el pull request ya fue revisado e integrado; la prueba funcional (PF) o no funcional (PNF) del requisito se registra aparte en el [plan de pruebas](../07-pruebas/plan-pruebas.md). Estado actualizado el 7 de diciembre de 2026. Las pruebas automatizadas de cada componente están en `backend/tests/` (PU-01 a PU-12 en `backend/tests/unitarias/test_calculo_estado.py`).

| Requisito | Módulo | Historias | Prueba | Componente (código) | Estado |
|---|---|---|---|---|---|
| RF-01 | M1 | HU-04 | PF-01 / `test_catalogo.py` | `backend/apps/catalogo/views.py`, `frontend/templates/catalogo/biblioteca.html` | Integrado en `main` (PR #2); 14 de 14 partes cargadas al integrar la rama de I4 (HU-23) |
| RF-02 | M2 | HU-08, HU-09 | PF-02 / `test_catalogo.py`, `test_importador.py` | Importador (HU-08): `backend/apps/catalogo/servicios/importador.py`, comando `importar_contenido`; ficha (HU-09): `backend/apps/catalogo/views.py`, `frontend/templates/catalogo/ficha.html` | Integrado en `main` (PR #2 y #4); introducciones de 5-1-2 y 5-6-2 en la rama de I4 (HU-23) |
| RF-03 | M1 | HU-07 | PF-03 / `test_catalogo.py` | `backend/apps/catalogo/views.py`, `frontend/templates/catalogo/mapa.html` | Integrado en `main` (PR #2) |
| RF-04 | M3 | HU-10 | PF-04 / `test_catalogo.py` | `frontend/templates/catalogo/ficha.html` | Integrado en `main` (PR #2); enlace y tipo de acceso de 5-1-2 y 5-6-2 en la rama de I4 (HU-23) |
| RF-05 | M4 | HU-11 | PF-05 | `backend/apps/evaluaciones/forms.py` (`OrganizacionForm`), `views.py` (`registrar_organizacion`), `frontend/templates/evaluaciones/organizacion_form.html`; pruebas en `backend/tests/integracion/test_organizaciones.py` | Integrado en `main` (PR #4) |
| RF-06 | M4 | HU-12 | PF-06 | `backend/apps/catalogo/servicios/lista.py` (`arbol_lista`), `backend/apps/evaluaciones/views.py` (`listas`, `lista_verificacion`), `frontend/templates/evaluaciones/lista_verificacion.html`, `_nodos_lista.html`; pruebas en `backend/tests/integracion/test_lista_verificacion.py` | Integrado en `main` (PR #4) |
| RF-07 | M4 | HU-13 | PF-07 / `test_marcar_items.py` | `backend/apps/evaluaciones/servicios/captura.py`, `views.py` (`marcar_item_vista`, `crear_evaluacion_vista`, `cerrar_evaluacion_vista`), `forms.py` (`NuevaEvaluacionForm`), `frontend/templates/evaluaciones/` (`lista_verificacion.html`, `_fila_item.html`, `_fila_item_htmx.html`, `_resumen_evaluacion.html`, `evaluacion_form.html`) | Integrado en `main` (PR #6) |
| RF-08 | M4 | HU-14 | PF-08 / `test_evidencias.py` | `backend/apps/evaluaciones/servicios/evidencias.py`, `forms.py` (`DetalleRespuestaForm`, `EvidenciaEnlaceForm`, `EvidenciaArchivoForm`), `views.py` (`item_evidencias`, `abrir_item_evidencias`, `eliminar_evidencia_vista`, `descargar_evidencia`), `frontend/templates/evaluaciones/item_evidencias.html` | Integrado en `main` (PR #6) |
| RF-09 | M5 | HU-15 | PU-01 a PU-12 | `backend/apps/evaluaciones/servicios/calculo.py`, `resultados.py` | Integrado en `main` (PR #1) |
| RF-10 | M5 | HU-16 | PU-01 a PU-12 | `backend/apps/evaluaciones/servicios/estado.py`, `indicadores.py` | Integrado en `main` (PR #1) |
| RF-11 | M5 | HU-17 | PF-09 | `backend/apps/evaluaciones/servicios/tablero.py`, `views.py`, `frontend/templates/evaluaciones/` | Integrado en `main` (PR #1 y #6); tablero integrado con las respuestas de HU-13 |
| RF-12 | M5 | HU-18 | PF-10 | `backend/apps/evaluaciones/servicios/resultados.py` (`brechas`), `views.py` (`brechas_evaluacion`), `frontend/templates/evaluaciones/brechas.html`; pruebas en `backend/tests/integracion/test_brechas.py` | Integrado en `main` (PR #4) |
| RF-13 | M6 | HU-20 | PF-11 | `backend/apps/reportes/servicios/` (`datos.py`, `pdf.py`, `xlsx.py`), `backend/apps/reportes/views.py` | Integrado en `main` (PR #1) |
| RF-14 | M5 | HU-19 | PF-12 | `backend/apps/evaluaciones/servicios/historial.py`, `comparacion.py` | Integrado en `main` (PR #1) |
| RF-15 | M7 | HU-21, HU-22 | PF-13 / `test_administracion.py`, `test_administracion_catalogo.py` | Usuarios y roles (HU-22): `backend/apps/cuentas/admin.py` (`UsuarioAdmin`), `models.py` (`Usuario.save`, `has_perm`); catálogo extensible (HU-21): `backend/apps/catalogo/admin.py`, `views.py` (`_familia_actual`), `frontend/templates/catalogo/biblioteca.html` | HU-21 y HU-22 integradas en `main` (PR #4 y #6) |
| RNF-01 | M4 | HU-13 | PNF-01 / `test_marcar_items.py` | `frontend/templates/catalogo/ficha.html` → `evaluaciones/lista_verificacion.html` (`_fila_item.html`, marcado en 2 clics desde la ficha con creación automática de evaluación) | Integrado en `main` (PR #6) |
| RNF-02 | E0 | HU-02 | PNF-02 / `test_marcar_items.py`, `test_evidencias.py` | `backend/apps/evaluaciones/models.py`, migración `0001_initial.py`, SQLite en `settings.py` | Integrado en `main` (PR #1 y #6, SQLite) |
| RNF-03 | E0 | HU-03 | PNF-03 | `backend/apps/cuentas/` (`models.py`, `permisos.py`, `decoradores.py`) | Integrado en `main` (PR #1 y #4); pruebas automatizadas de permisos en verde |
| RNF-04 | Todos | HU-24 | PNF-04 | | Pendiente |
| RNF-05 | E0 | HU-01 | PNF-05 | | Integrado en `main` (PR #1): repositorio, README y comentarios |
| RNF-06 | Cierre | HU-25 | PNF-06 | `docs/09-entrega/manual-tecnico.md`; instalación limpia probada el 2026-12-07 en el equipo de I1 (128 pruebas) y en macOS en el equipo de I2 (`migrate`, `importar_contenido` de 14 normas y 150 pruebas en verde) | En progreso: manual técnico en `main` (PR #4); instalación limpia probada el 7 dic en el equipo de I1 y en macOS en el de I2 (150 pruebas); falta la URL de HU-28 |
| RNF-07 | Todos | HU-24 | PNF-07 | | Pendiente |

## Trazabilidad de funciones mínimas de M1 sin código RF

Estas funciones adicionales de M1 se especifican en [requisitos funcionales](funcionales.md). HU-07 está asociada a RF-03 en la matriz anterior.

| Función | Historia | Prueba | Componente (código) | Estado |
|---|---|---|---|---|
| Índice general y navegación anterior/siguiente | HU-05 | `test_catalogo.py` / `test_guia_muestra_indice_y_navegacion` | `backend/apps/catalogo/views.py`, `frontend/templates/catalogo/guia.html` | Integrado en `main` (PR #2) |
| Búsqueda por código, título e introducción | HU-06 | `test_catalogo.py` / `test_busqueda_encuentra_por_codigo_titulo_o_introduccion`, `test_busqueda_sin_resultados_muestra_mensaje` | `backend/apps/catalogo/views.py`, `frontend/templates/catalogo/buscar.html` | Integrado en `main` (PR #2) |

