# Informe de pruebas

Respalda los ítems IS.4 e IS.5 del Perfil Básico. Los casos y los criterios están en el [plan de pruebas](plan-pruebas.md).

## Datos de la ejecución

| Dato | Valor |
|---|---|
| Fecha | 14 de diciembre de 2026 |
| Versión (commit de `main`) | `c5d3fe0` |
| Entorno | Windows 11, Python 3.11.9, Django 5.2.20, SQLite |
| Comando | `python -m pytest`, desde `backend/`, sobre una copia limpia del commit |
| Ejecutado por | Andrea Raura (I4), con apoyo de Claude Code |
| Resultado | 153 pruebas ejecutadas, 153 aprobadas, 0 fallidas |

## Pruebas automatizadas por archivo

| Archivo | Nivel | Pruebas | Qué cubre |
|---|---|---|---|
| `tests/unitarias/test_calculo_estado.py` | Unitarias | 27 | RN-01 y RN-02: casos PU-01 a PU-12, casos límite y conteos |
| `tests/unitarias/test_permisos_matriz.py` | Unitarias | 8 | RN-04: matriz de permisos por rol |
| `tests/unitarias/test_historial_puro.py` | Unitarias | 6 | RF-14: comparación de evaluaciones |
| `tests/integracion/test_importador.py` | Integración | 14 | HU-08: carga de contenido YAML |
| `tests/integracion/test_evidencias.py` | Integración | 13 | HU-14: evidencias, validaciones y permisos |
| `tests/integracion/test_acceso_por_rol.py` | Integración | 12 | HU-03: sesión, contraseña con hash y permisos en el servidor |
| `tests/integracion/test_resultados.py` | Integración | 10 | Agregados, brechas e historial |
| `tests/integracion/test_organizaciones.py` | Integración | 9 | HU-11: registro de organizaciones |
| `tests/integracion/test_administracion.py` | Integración | 8 | HU-22: usuarios y roles |
| `tests/integracion/test_marcar_items.py` | Integración | 8 | HU-13: marcado de ítems y evaluaciones |
| `tests/integracion/test_reportes.py` | Integración | 8 | HU-20: PDF y hoja de cálculo |
| `tests/integracion/test_catalogo.py` | Integración | 7 | HU-04 a HU-10: biblioteca, búsqueda, mapa y ficha |
| `tests/integracion/test_lista_verificacion.py` | Integración | 7 | HU-12: lista por proceso, actividad y tarea |
| `tests/integracion/test_brechas.py` | Integración | 6 | HU-18: brechas y acciones de mejora |
| `tests/integracion/test_vistas_tablero.py` | Integración | 6 | HU-17 y HU-19: tablero, detalle e historial |
| `tests/integracion/test_administracion_catalogo.py` | Integración | 4 | HU-21: catálogo extensible y multifamilia |

Total: 41 unitarias y 112 de integración.

## Casos unitarios de cálculo y estado

| ID | % obtenido | Estado obtenido | Resultado |
|---|---|---|---|
| PU-01 | 0 | No iniciado | Aprobado |
| PU-02 | 10 | En inicio | Aprobado |
| PU-03 | 40 | En progreso | Aprobado |
| PU-04 | 80 | Casi conforme | Aprobado |
| PU-05 | 100 | Conforme (con evidencias) | Aprobado |
| PU-06 | 0 | En inicio | Aprobado |
| PU-07 | 56,25 | En progreso | Aprobado |
| PU-08 | 100 | Conforme (con evidencias) | Aprobado |
| PU-09 | 39,75 | En inicio | Aprobado |
| PU-10 | 99,75 | Casi conforme | Aprobado |
| PU-11 | Sin valor | Sin ítems aplicables | Aprobado |
| PU-12 | 50 | En progreso | Aprobado |

## Casos funcionales

"Aprobado (automatizado)" significa que una prueba de integración comprueba el comportamiento del servidor. No sustituye el recorrido manual que pide el plan.

| ID | Requisito | Estado | Evidencia | Pendiente del recorrido manual |
|---|---|---|---|---|
| PF-01 | RF-01 | Aprobado (automatizado) | `test_catalogo.py` | |
| PF-02 | RF-02 | Aprobado (automatizado) | `test_catalogo.py`, `test_importador.py` | Contrastar las fichas en borrador con cada documento |
| PF-03 | RF-03 | Aprobado (automatizado) | `test_catalogo.py` | Probar con teclado |
| PF-04 | RF-04 | Aprobado (automatizado) | `test_catalogo.py` | Abrir cada enlace real |
| PF-05 | RF-05 | Aprobado (automatizado) | `test_organizaciones.py` | |
| PF-06 | RF-06 | Aprobado (automatizado) | `test_lista_verificacion.py` | |
| PF-07 | RF-07 | Aprobado (automatizado) | `test_marcar_items.py` | |
| PF-08 | RF-08 | Aprobado (automatizado) | `test_evidencias.py` | Adjuntar y descargar en el sitio desplegado |
| PF-09 | RF-11 | Aprobado (automatizado) | `test_vistas_tablero.py` | |
| PF-10 | RF-12 | Aprobado (automatizado) | `test_brechas.py` | |
| PF-11 | RF-13 | Aprobado (automatizado) | `test_reportes.py` | Revisar el aspecto de los archivos |
| PF-12 | RF-14 | Aprobado (automatizado) | `test_vistas_tablero.py`, `test_resultados.py` | |
| PF-13 | RF-15 | Aprobado (automatizado) | `test_administracion.py`, `test_administracion_catalogo.py` | |

## Comprobaciones manuales en el sitio desplegado

Realizadas el 14 de diciembre de 2026 por Andrea Raura en https://mattariell.pythonanywhere.com/. No se registró el commit desplegado.

| Comprobación | Resultado |
|---|---|
| La biblioteca muestra las 14 normas y el contenido suma 217 ítems | Correcto |
| Crear usuarios con los roles administrador, evaluador y consultor | Correcto |
| Evaluar y cerrar una evaluación (30,2 %, 34 de 72 respondidos, "En inicio") | Correcto según RN-02 |

## Casos no funcionales

| ID | Requisito | Estado | Observación |
|---|---|---|---|
| PNF-01 | RNF-01 | Aprobado (automatizado) | Marcado en dos clics desde la ficha (`test_marcar_items.py`) |
| PNF-02 | RNF-02 | No ejecutado | Hay que registrar, reiniciar el servidor y consultar |
| PNF-03 | RNF-03 | Parcial | Hash y permisos en el servidor aprobados; falta revisar la base manualmente |
| PNF-04 | RNF-04 | No ejecutado | Falta medir la carga de ficha y lista |
| PNF-05 | RNF-05 | Parcial | Repositorio con README y comentarios; falta la revisión final |
| PNF-06 | RNF-06 | Ejecutado el 7 de diciembre | Según la [trazabilidad](../01-requisitos/trazabilidad.md): equipo de I1 (128 pruebas) y macOS de I2 (150 pruebas) |
| PNF-07 | RNF-07 | No ejecutado | Falta auditoría de accesibilidad y recorrido con teclado |

## Defectos encontrados y correcciones

| N.º | Detectado en | Defecto | Corrección | Estado |
|---|---|---|---|---|
| D-01 | Pruebas de integración, 5 dic | La consulta de resultados fallaba con "la anotación `evidencias` entra en conflicto con un campo del modelo" | Se renombró la anotación | Corregido |
| D-02 | Pruebas de integración, 5 dic | Una prueba creaba tres usuarios con el mismo correo y violaba la unicidad | Un nombre de usuario distinto para cada rol | Corregido |
| D-03 | Revisión del pull request #2, 6 dic | Documentos con caracteres rotos, tres YAML sin tildes y uno ilegible | YAML restaurados en el pull request; documentos corregidos en `93772e5` | Corregido |
| D-04 | 13 dic | Los campos de fecha aparecían vacíos y al guardar se perdía la fecha | Formato AAAA-MM-DD y prueba de regresión (`7cee84f`) | Corregido |

## Observaciones abiertas

- La ficha de 29110-1-1 menciona las características de una VSE pero no las indica.
- El aviso de más de 25 personas aparece en el registro de la aplicación, no en el panel de administración.

## Resultado final

Las 153 pruebas automatizadas están aprobadas. Quedan sin ejecutar PNF-02, PNF-04 y PNF-07, y parciales PNF-03 y PNF-05, por lo que no se declara la verificación completa.

| Elaboró | Revisó | Fecha |
|---|---|---|
| Andrea Raura | Pendiente | |
