# Documento de mantenimiento

Versión 1.0, 7 de diciembre de 2026. Explica cómo corregir, actualizar y ampliar iso_board_29110 después de la entrega. Respalda el ítem IS.6.1 y acompaña al [manual técnico](manual-tecnico.md) y al [manual de usuario](manual-usuario.md). I2 revisa la parte técnica (HU-25).

## Estructura del sistema

Monolito web en tres capas con Python, Django y SQLite. Ver [arquitectura](../02-arquitectura/arquitectura.md), [stack](../02-arquitectura/stack.md) y [modelo de datos](../03-base-de-datos/modelo-datos.md).

| Carpeta | Contenido |
|---|---|
| `backend/config/` | Configuración de Django (`settings.py`, rutas principales) |
| `backend/apps/catalogo/` | Familias, normas, apartados e ítems; biblioteca, ficha, mapa; importador (`servicios/importador.py`, comando `importar_contenido`) y árbol de la lista (`servicios/lista.py`) |
| `backend/apps/evaluaciones/` | Organizaciones, evaluaciones, respuestas y evidencias; cálculo, estado, tablero, brechas e historial en `servicios/` |
| `backend/apps/reportes/` | Exportación a PDF y hoja de cálculo |
| `backend/apps/cuentas/` | Usuario con rol, matriz de permisos (`permisos.py`) y panel de usuarios |
| `backend/tests/` | Pruebas unitarias e integración |
| `frontend/templates/`, `frontend/static/` | Plantillas por módulo, JavaScript y estilos |
| `contenido/iso-29110/` | Un YAML por norma: ficha y lista de verificación |

Reglas que conviene no romper: las vistas y plantillas no calculan porcentajes ni estados; el cálculo y el estado son funciones puras con pruebas; ningún código de la 29110 se escribe fijo en la lógica.

## Entorno de desarrollo

- Python 3.10 o superior (el proyecto apunta a 3.12; se probó también con 3.14).
- Dependencias declaradas en `backend/requirements.txt`. Versiones instaladas y probadas el 7 de diciembre de 2026:

| Paquete | Rango declarado | Versión probada |
|---|---|---|
| Django | `>=5.2,<5.3` | 5.2.20 |
| PyYAML | `>=6.0` | 6.0.4 |
| reportlab | `>=4.0` | 5.1.3 |
| openpyxl | `>=3.1` | 3.1.5 |
| pytest | `>=8.0` | 9.2.0 |
| pytest-django | `>=4.8` | 4.14.0 |

- Comandos, desde `backend/` con el entorno activo (detalle en el [manual técnico](manual-tecnico.md)):

| Tarea | Comando |
|---|---|
| Instalar dependencias | `pip install -r requirements.txt` |
| Crear o actualizar la base | `python manage.py migrate` |
| Crear migraciones tras cambiar un modelo | `python manage.py makemigrations` |
| Cargar contenido | `python manage.py importar_contenido` |
| Crear administrador | `python manage.py createsuperuser` |
| Ejecutar | `python manage.py runserver` |
| Pruebas | `python -m pytest` |

Solo I2 integra migraciones de la app `evaluaciones`, para evitar conflictos (ver el [plan del proyecto](../08-gestion-29110/02-plan-del-proyecto.md)).

## Contenido de las normas

Los YAML de `contenido/` son la fuente oficial. Para corregir una norma, edite su YAML y vuelva a importar con `python manage.py importar_contenido`. El formato y las reglas están en [carga de contenido](../03-base-de-datos/carga-contenido.md). Un cambio hecho solo desde el panel de administración se pierde en la siguiente importación si no se copia al YAML.

- Para agregar una parte nueva, cree su YAML en `contenido/iso-29110/` siguiendo el de otra parte e impórtelo. No hace falta tocar código.
- Para registrar otra familia (por ejemplo ISO 9001), cree sus YAML con `familia: ISO 9001`, o regístrela desde el panel. La administración completa del contenido desde la interfaz es la HU-21.
- Para no borrar un ítem que ya tiene respuestas, desactívelo desde el panel (campo «activo»). El importador no desactiva ítems que desaparecen del YAML.

Revisión de enlaces oficiales: antes de cada entrega o semestre, abra el `enlace_oficial` de cada YAML, confirme que la página existe y que el tipo de acceso (gratuito, pago o institucional) sigue igual, actualice `enlace_verificado_el` con la fecha de la revisión y reimporte. Anote el resultado en [familia-29110.md](../04-contenido/familia-29110.md).

## Operación

- **Despliegue:** la URL y el proveedor se definen en HU-28 (I2). Los requisitos que debe cumplir cualquier alojamiento están en la sección 10 del [manual técnico](manual-tecnico.md).
- **Variables de entorno:** `DJANGO_DEBUG`, `DJANGO_SECRET_KEY`, `DJANGO_ALLOWED_HOSTS`, `DJANGO_DB_PATH` y `DJANGO_MEDIA_ROOT`. Su significado está en el manual técnico. Los valores reales de producción no se escriben en el repositorio.
- **Copia y restauración:** con el servidor detenido, copie el archivo SQLite y la carpeta de evidencias; para restaurar, reemplácelos por la copia. Registre cada copia en los [reportes de avance](../08-gestion-29110/04-reportes-de-avance.md).
- **Alta y baja de usuarios:** desde el panel de administración (botón «Administración»). Solo entra el rol administrador; el acceso al panel lo da el rol, no la casilla `is_staff`. Para dar de baja a alguien con evaluaciones, desactívelo en lugar de eliminarlo. Si no queda ningún administrador, `python manage.py createsuperuser` crea uno.

## Cómo hacer un cambio

1. Registrar la [solicitud de cambio](../08-gestion-29110/05-solicitudes-de-cambio.md) si modifica el alcance.
2. Crear una rama a partir de `main`.
3. Programar el cambio con sus pruebas y ejecutar `python -m pytest`.
4. Actualizar requisitos, [backlog](../05-backlog/backlog.md) y [trazabilidad](../01-requisitos/trazabilidad.md).
5. Abrir un pull request revisado por otra persona.
6. Etiquetar la nueva versión y desplegar.

## Problemas conocidos

Situación al 7 de diciembre de 2026.

| Problema | Efecto | Solución temporal o siguiente paso |
|---|---|---|
| Marcado de ítems (HU-13) y evidencias (HU-14) sin implementar | La lista de verificación no se puede responder desde la interfaz | Las respuestas solo se pueden cargar desde el panel de administración; completar HU-13 y HU-14 (I2) |
| Administración de contenido propia (HU-21) sin implementar | Normas e ítems se editan con el panel genérico de Django | Usar el panel y copiar los cambios al YAML |
| Sistema sin desplegar (HU-28) | No hay URL pública ni usuario de prueba para el docente | Seguir la sección 10 del manual técnico |
| 4 de las 14 partes sin YAML (3-2, 4-1, 5-1-1, 5-1-3) | Esas fichas no existen; algunos vínculos entre normas quedan pendientes | Redactar sus YAML; los vínculos se crean al reimportar |
| Ítems de normas de pago derivados solo del resumen público | Pueden no coincidir con las tareas reales de la norma | Contrastarlos con una copia institucional (RN-06) |
| En pantallas de menos de unos 1400 px el menú parte «Listas de verificación» en dos líneas | Solo estética | Acortar la etiqueta o ajustar el menú |
| Un administrador puede quitarse el rol a sí mismo | El sistema puede quedar sin administradores | `python manage.py createsuperuser` |
