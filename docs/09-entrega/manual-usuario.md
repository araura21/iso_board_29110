# Manual de usuario de iso_board_29110

Versión 1.0, 7 de diciembre de 2026. Entregable 5 (HU-25).

iso_board_29110 es una aplicación web para consultar las partes de la familia ISO/IEC 29110 y medir cuánto aplica una organización cada norma. Este manual explica cómo usarla según su rol. Las capturas se tomaron en un equipo local con una organización ficticia, «Empresa de demostración».

## 1. Roles

Cada usuario tiene un rol, y el sistema solo muestra lo que ese rol puede hacer. Si alguien intenta entrar a una página que no le corresponde, recibe un aviso de acceso denegado.

| Acción | Administrador | Evaluador | Consultor |
|---|---|---|---|
| Consultar biblioteca, fichas, listas y tablero | Sí | Sí | Sí |
| Exportar reportes en PDF y hoja de cálculo | Sí | Sí | Sí |
| Registrar organizaciones y acciones de mejora | Sí | Sí | No |
| Administrar usuarios, normas, apartados e ítems | Sí | No | No |

El administrador crea las cuentas y asigna los roles (sección 10). No hay registro abierto.

## 2. Ingresar y salir

1. Abra la dirección del sistema en el navegador.
2. Escriba su usuario y su contraseña y pulse **Ingresar**.
3. Para terminar, pulse **Salir** en la esquina superior derecha.

![Pantalla de ingreso](imagenes/ingreso.png)

El menú superior tiene cinco secciones: **Biblioteca**, **Guía**, **Mapa**, **Listas de verificación** y **Tablero**. Al lado está el buscador. El administrador ve además el botón **Administración**.

## 3. Biblioteca

La biblioteca muestra las partes de la familia agrupadas por tipo de documento: visión general, perfiles, evaluación y certificación, y guías. Cada tarjeta indica el código, la edición y el propósito de la parte. Pulse **Ver ficha** para abrir la información completa.

![Biblioteca](imagenes/biblioteca.png)

Para buscar una norma, escriba una palabra en el buscador del menú o en el de la biblioteca. La búsqueda revisa el código, el título y la introducción de cada parte.

![Resultados de búsqueda](imagenes/busqueda.png)

## 4. Guía por capítulos y mapa

La **Guía** presenta las partes como capítulos de un libro. A la izquierda está el índice general; con **Anterior** y **Siguiente** se pasa de una parte a otra.

![Guía por capítulos](imagenes/guia.png)

El **Mapa** muestra la familia completa en un solo vistazo. Cada tarjeta es un enlace a su ficha. Se puede recorrer con el teclado: la tecla Tab pasa de una tarjeta a otra y Enter abre la ficha.

![Mapa de la familia](imagenes/mapa.png)

## 5. Ficha de una norma y acceso al documento oficial

La ficha reúne lo que el equipo investigó de cada parte: propósito, introducción, contenido principal, audiencia, perfiles relacionados, normas vinculadas y las fuentes consultadas.

![Ficha de una norma](imagenes/ficha.png)

Arriba a la derecha hay dos botones:

- **Descargar o consultar norma** abre la página oficial del documento. Junto al botón se indica si el acceso es gratuito, de pago o institucional, y la fecha en que se verificó el enlace. El sistema no guarda copias de las normas de pago.
- **Ver lista de verificación** abre la lista de esa parte.

## 6. Listas de verificación

Cada norma tiene su lista, organizada por proceso, actividad y, cuando corresponde, tarea. Para cada ítem se muestra el código, el enunciado, el producto esperado y los roles responsables. Puede llegar a una lista desde la ficha o desde **Listas de verificación** en el menú.

![Lista de verificación](imagenes/lista-verificacion.png)

> **En construcción.** Marcar cada ítem como Cumple, Cumple parcialmente, No cumple o No aplica, y adjuntar evidencias, corresponde a las historias HU-13 y HU-14, que no estaban terminadas al 7 de diciembre de 2026. Esta sección se completará cuando se integren.

## 7. Registrar una organización

Solo evaluador y administrador.

1. Entre a **Tablero** y pulse **Registrar organización**.
2. Llene el nombre, el tamaño del equipo (número de personas) y el perfil objetivo. Los tres campos son obligatorios.
3. Pulse **Registrar**. El sistema abre el tablero de la organización nueva.

Si el equipo tiene más de 25 personas, la organización se registra igual, pero aparece un aviso: la ISO/IEC 29110 está pensada para entidades muy pequeñas.

![Registrar organización](imagenes/registrar-organizacion.png)

## 8. Tablero de estado

El **Tablero** lista todas las organizaciones con su cumplimiento y su estado.

![Tablero general](imagenes/tablero-general.png)

Al pulsar el nombre de una organización se abre su tablero: cumplimiento global, estado, normas evaluadas y número de brechas, con un gráfico por norma y otro con la distribución de respuestas. La tabla inferior lleva al **Detalle** y al **Historial** de cada norma.

![Tablero de una organización](imagenes/tablero-organizacion.png)

El detalle de una evaluación muestra el cumplimiento de cada proceso.

![Detalle de una evaluación](imagenes/detalle-evaluacion.png)

### Cómo se calcula el porcentaje

Cumplimiento (%) = (C + 0,5 × P) / (T − NA) × 100, donde C son los ítems que cumplen, P los que cumplen parcialmente, NA los que no aplican y T el total de ítems de la norma. Un ítem sin respuesta cuenta en T y no suma.

| Cumplimiento | Estado |
|---|---|
| Ningún ítem evaluado | No iniciado |
| Mayor que 0 % y menor que 40 % | En inicio |
| De 40 % a menos de 80 % | En progreso |
| De 80 % a menos de 100 % | Casi conforme |
| 100 % con evidencia en cada ítem que cumple | Conforme |

Si una norma llega a 100 % pero algún ítem marcado como Cumple no tiene evidencia, el estado queda en Casi conforme y el detalle muestra qué evidencias faltan.

## 9. Brechas, historial y reportes

**Brechas.** Desde el detalle de una evaluación, pulse **Ver brechas y acciones de mejora**. Aparecen solo los ítems marcados como No cumple o Cumple parcialmente. El evaluador y el administrador escriben la acción de mejora de cada uno y pulsan **Guardar**; el consultor solo la lee. Si la evaluación está cerrada, nadie puede editarla.

![Brechas y acciones de mejora](imagenes/brechas.png)

**Historial.** El historial de una norma muestra cómo cambió el cumplimiento de la organización en el tiempo. Al elegir dos evaluaciones en el formulario de comparación, el sistema indica qué ítems mejoraron o empeoraron.

![Historial de una norma](imagenes/historial.png)

**Reportes.** En el tablero de una organización, los botones **Exportar PDF** y **Exportar hoja de cálculo** descargan el estado de cada norma con la fecha y el responsable. Los tres roles pueden exportar.

## 10. Administración

Solo el administrador ve el botón **Administración** del menú. Desde el panel puede:

- Crear usuarios: en **Usuarios**, pulse **Añadir usuario**, escriba el nombre de usuario, el correo, el rol y la contraseña dos veces, y pulse **Guardar**. La contraseña se guarda cifrada.
- Cambiar el rol de un usuario o desactivarlo. Desactive en lugar de eliminar a quien tenga evaluaciones, para no perder el historial.
- Consultar y editar normas, apartados e ítems. Las normas se cargan desde archivos YAML (ver el manual técnico); un cambio hecho solo en el panel se pierde en la siguiente importación si no se copia al YAML.

![Lista de usuarios](imagenes/admin-usuarios.png)

![Añadir usuario](imagenes/admin-nuevo-usuario.png)

## 11. Problemas frecuentes

| Problema | Qué hacer |
|---|---|
| «Acceso denegado» o error 403 | Su rol no permite esa acción. Pida al administrador que revise su rol. |
| No veo el botón **Administración** | Solo aparece para el rol administrador. |
| No veo **Registrar organización** | Solo aparece para evaluador y administrador. |
| El botón del documento oficial lleva a una página de compra | Esa norma es de pago; el sistema solo enlaza a la fuente oficial. |
| Una ficha no tiene lista de verificación | Esa parte todavía no tiene ítems cargados; avise al administrador. |
