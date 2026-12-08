# Manual técnico de instalación de iso_board_29110

Versión 1.0, 7 de diciembre de 2026. Entregable 5 (HU-25, RNF-06).

Este manual explica cómo instalar, configurar, ejecutar y probar iso_board_29110 en un equipo nuevo. Los comandos están para Windows (PowerShell) y para Linux o macOS. La arquitectura y las decisiones técnicas están en el [informe técnico](informe-tecnico/) y en [docs/02-arquitectura](../02-arquitectura/arquitectura.md).

![Arquitectura en capas](imagenes/arquitectura.png)

## 1. Requisitos

| Componente | Versión | Comprobación |
|---|---|---|
| Python | 3.10 o superior (se recomienda 3.12) | `python --version` |
| Git | Cualquier versión reciente | `git --version` |
| Navegador | Edge, Chrome o Firefox actuales | |
| Espacio en disco | Unos 200 MB con el entorno virtual | |

No hace falta un servidor de base de datos: el sistema usa SQLite, que guarda todo en un archivo.

## 2. Obtener el código

```powershell
git clone https://github.com/araura21/iso_board_29110.git
cd iso_board_29110
```

## 3. Crear el entorno virtual e instalar las dependencias

Windows (PowerShell):

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r backend/requirements.txt
```

Linux o macOS:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r backend/requirements.txt
```

Si PowerShell no deja ejecutar `Activate.ps1`, habilítelo solo para la ventana actual con `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` y repita la activación. Las dependencias son Django 5.2, PyYAML, ReportLab, openpyxl, pytest y pytest-django.

Desde aquí, todos los comandos se ejecutan con el entorno activado y dentro de la carpeta `backend/`:

```powershell
cd backend
```

## 4. Crear la base de datos

```powershell
python manage.py migrate
```

Crea el archivo `backend/db.sqlite3` con todas las tablas.

## 5. Cargar el contenido de las normas

```powershell
python manage.py importar_contenido
```

Lee los archivos YAML de `contenido/iso-29110/` y carga normas, apartados e ítems. El comando muestra cada norma importada. Puede mostrar avisos de «normas vinculadas aún no cargadas»: son vínculos a partes cuyo YAML todavía no existe, y se crean solos al volver a importar cuando ese archivo exista.

Si un archivo tiene un error (código repetido, campo obligatorio vacío, enlace que no empieza con http o https), el comando no importa nada y lista los errores. Corríjalos en el YAML y vuelva a ejecutarlo. Se puede ejecutar las veces que haga falta: actualiza por código y nunca borra evaluaciones.

## 6. Crear el primer administrador

```powershell
python manage.py createsuperuser
```

Pide usuario, correo y contraseña. Este usuario queda con el rol administrador y desde el panel de administración crea al resto de usuarios con su rol (ver el [manual de usuario](manual-usuario.md), sección 10).

## 7. Ejecutar el sistema

```powershell
python manage.py runserver
```

Abra http://127.0.0.1:8000/ en el navegador e ingrese con el administrador. Para detener el servidor, pulse Ctrl+C en la terminal.

## 8. Ejecutar las pruebas

```powershell
python -m pytest
```

Ejecuta las pruebas unitarias (`tests/unitarias/`) y de integración (`tests/integracion/`). Usan una base temporal propia, así que no tocan `db.sqlite3`. Al 7 de diciembre de 2026 el resultado esperado es `128 passed`.

## 9. Variables de entorno

Ninguna es necesaria en desarrollo. En producción se deben definir las tres primeras.

| Variable | Uso | Valor por defecto |
|---|---|---|
| `DJANGO_DEBUG` | `1` en desarrollo, `0` en producción | `1` |
| `DJANGO_SECRET_KEY` | Clave secreta; obligatoria si `DJANGO_DEBUG=0` | clave local de desarrollo |
| `DJANGO_ALLOWED_HOSTS` | Dominios desde los que se atiende, separados por comas | `localhost,127.0.0.1` |
| `DJANGO_DB_PATH` | Ruta del archivo SQLite | `backend/db.sqlite3` |
| `DJANGO_MEDIA_ROOT` | Carpeta de los archivos de evidencias | `backend/media/` |

Para generar una clave secreta:

```powershell
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

Los secretos, la base de datos y las evidencias no se suben al repositorio.

## 10. Puesta en producción

La URL y el proveedor de alojamiento se definen en la historia HU-28 (responsable I2) y se agregarán a este manual cuando estén listos. Cualquier alojamiento debe cumplir esto:

1. Definir `DJANGO_DEBUG=0`, `DJANGO_SECRET_KEY` y `DJANGO_ALLOWED_HOSTS` con el dominio real.
2. Conservar en disco persistente el archivo SQLite y la carpeta de evidencias (`DJANGO_DB_PATH` y `DJANGO_MEDIA_ROOT`). Si el disco se borra en cada despliegue, se pierden las evaluaciones.
3. Ejecutar `python manage.py migrate` e `importar_contenido` después de cada despliegue.
4. Ejecutar `python manage.py collectstatic` y servir la carpeta `backend/staticfiles/` desde el servidor web, porque con `DJANGO_DEBUG=0` Django no sirve los archivos estáticos.
5. Crear el usuario de prueba para el docente desde el panel de administración.

## 11. Copia de seguridad y restauración

Los datos del sistema son dos: el archivo SQLite y la carpeta de evidencias. El contenido de las normas está en los YAML del repositorio.

- **Copia:** detenga el servidor y copie `db.sqlite3` y la carpeta `media/` a otro medio, con la fecha en el nombre.
- **Restauración:** detenga el servidor, reemplace ambos por la copia y vuelva a iniciarlo.

## 12. Solución de problemas

| Síntoma | Causa probable | Solución |
|---|---|---|
| `ModuleNotFoundError: No module named 'django'` | El entorno virtual no está activo | Active `.venv` (paso 3) |
| `no such table` al abrir una página | Falta crear la base | `python manage.py migrate` |
| La biblioteca aparece vacía | No se importó el contenido | `python manage.py importar_contenido` |
| `DisallowedHost` | El dominio no está en `DJANGO_ALLOWED_HOSTS` | Agregue el dominio a la variable |
| `ImproperlyConfigured: Defina DJANGO_SECRET_KEY` | `DJANGO_DEBUG=0` sin clave secreta | Defina `DJANGO_SECRET_KEY` |
| La página se ve sin estilos en producción | Los estáticos no se están sirviendo | Paso 4 de la sección 10 |
| `Error: That port is already in use` | Otro proceso usa el puerto 8000 | `python manage.py runserver 8001` |
| No hay ningún administrador | Se quitó el rol a todos | `python manage.py createsuperuser` |
