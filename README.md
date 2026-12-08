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

- Python 3.10 o superior (el proyecto apunta a 3.12; Django 5.2 necesita 3.10+). Compruebe con `python --version`.
- Git.

El paso a paso completo, con variables de entorno, puesta en producción y solución de problemas, está en el [manual técnico](docs/09-entrega/manual-tecnico.md).

## Instalación desde cero

1. Clonar el repositorio y entrar a la carpeta:

```bash
git clone https://github.com/araura21/iso_board_29110.git
cd iso_board_29110
```

2. Crear y activar el entorno virtual, e instalar las dependencias.

Windows (PowerShell):

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r backend/requirements.txt
```

Si PowerShell no deja ejecutar `Activate.ps1`, habilítelo solo para esa ventana con `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` y vuelva a activar.

Linux o macOS:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r backend/requirements.txt
```

3. Crear la base de datos, cargar el contenido de las normas y crear el primer administrador (desde `backend/`, con el entorno activo):

```bash
cd backend
python manage.py migrate
python manage.py importar_contenido
python manage.py createsuperuser   # queda con rol administrador
```

`importar_contenido` puede mostrar avisos de «normas vinculadas aún no cargadas»: son vínculos a partes cuyo YAML todavía no existe y no impiden la carga.

## Ejecución

Desde la carpeta `backend/`, con el entorno activo:

```bash
python manage.py runserver
```

Abrir http://127.0.0.1:8000/ e ingresar con el administrador. Los demás usuarios y su rol (administrador, evaluador o consultor) se crean desde `/admin/` (enlace "Administración" del menú). Solo entra el rol administrador: el acceso al panel lo da el rol, no la casilla `is_staff` de Django. Si el sistema se queda sin administradores, `python manage.py createsuperuser` crea uno nuevo.

## Actualizar el contenido

Para corregir una norma, edite su YAML en `contenido/iso-29110/` y vuelva a importar desde `backend/`:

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
