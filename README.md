# iso_board_29110

Biblioteca digital, listas de verificación y tablero de estado de la familia ISO/IEC 29110. Proyecto académico de Aseguramiento de la Calidad del Software (ESPE). La documentación está en [docs/](docs/README.md).

## Estructura

| Carpeta | Contenido |
|---|---|
| `backend/` | Proyecto Django: configuración, lógica de negocio, datos y pruebas |
| `frontend/` | Plantillas HTML y archivos estáticos (JavaScript) |
| `contenido/` | YAML de normas y listas |
| `docs/` | Documentación del proyecto |

## Requisitos

- Python 3.10 o superior (el proyecto apunta a 3.12; Django 5.2 necesita 3.10+).
- Git.

## Instalación

```bash
python -m venv .venv
# Windows
.venv\Scripts\activate
# Linux o macOS
source .venv/bin/activate

pip install -r backend/requirements.txt
cd backend
python manage.py migrate
python manage.py createsuperuser   # queda con rol administrador
```

## Ejecución

Desde la carpeta `backend/`:

```bash
python manage.py runserver
```

Abrir http://127.0.0.1:8000/. Los usuarios y su rol (administrador, evaluador o consultor) se crean desde `/admin/` (enlace "Administración" del menú). Solo entra el rol administrador: el acceso al panel lo da el rol, no la casilla `is_staff` de Django. Si el sistema se queda sin administradores, `python manage.py createsuperuser` crea uno nuevo.

## Importación de contenido

Desde la carpeta `backend/`, después de `migrate`:

```bash
python manage.py importar_contenido            # todos los YAML de contenido/
python manage.py importar_contenido ruta.yaml  # uno o varios archivos o carpetas
```

Se puede ejecutar las veces que haga falta: actualiza por código, no duplica y no borra evaluaciones. Si un archivo tiene errores (códigos repetidos, campos obligatorios vacíos, enlaces que no son http o https), no importa nada y lista los errores.

## Pruebas

Desde la carpeta `backend/`:

```bash
python -m pytest
```

Las pruebas unitarias del cálculo y del estado (casos PU-01 a PU-12 del [plan de pruebas](docs/07-pruebas/plan-pruebas.md)) están en `backend/tests/unitarias/`; las de integración, en `backend/tests/integracion/`.

## Variables de entorno

| Variable | Uso | Por defecto |
|---|---|---|
| `DJANGO_DEBUG` | `1` en desarrollo, `0` en producción | `1` |
| `DJANGO_SECRET_KEY` | Clave secreta; obligatoria si `DJANGO_DEBUG=0` | clave local de desarrollo |
| `DJANGO_ALLOWED_HOSTS` | Dominios separados por comas | `localhost,127.0.0.1` |
| `DJANGO_DB_PATH` | Ruta del archivo SQLite | `backend/db.sqlite3` |
| `DJANGO_MEDIA_ROOT` | Carpeta de evidencias | `backend/media/` |

La base de datos, las evidencias y los secretos no se suben al repositorio.
