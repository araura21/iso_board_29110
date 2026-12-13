---
version: 1
slug: "frontend-templates-base-html"
primary_target: "frontend/templates/base.html"
related_targets: ["frontend/templates","frontend/static/css/app.css"]
---

# Superficie: aplicación completa (frontend/templates)

Modo: Operate. Audiencia principal: el docente que califica (demo de 10 min en proyector y revisión posterior en escritorio). Tarea: recorrer biblioteca, ficha, lista de verificación, evidencias y tablero, y comprobar que el número sale de la fórmula. Alcance: las 25 plantillas, base.html y app.css. Restricciones: Bootstrap 5.3 + HTMX + Chart.js se mantienen; vistas y plantillas no calculan; accesibilidad (contraste, teclado, alt).

## Direction contract

THESIS: La aplicación se lee como la propia norma: cada pantalla es una cláusula numerada, con el número colgado en el margen y la conformidad alineada a su lado. Rechaza el panel SaaS de tarjetas con sombra y barra oscura.

OWN-WORLD: Papel blanco puro, tinta casi negra #111418, banda roja de cubierta #D52B1E de 8 px en el borde superior, azul de norma #1F4E8C para enlaces y rótulos, reglas grises #E6E8EB de 1 px y reglas negras de 1 px para separar secciones. Archivo como única familia (400/500/700). Controles rectangulares sin radio, segmentados con borde negro; seleccionado = relleno con el color del valor (C verde #1B6B3A, P ámbar #E0A526, NC rojo #B42318, NA gris #5B6470), porque los estados llevan color solo donde significan algo y el docente lee la lista en un proyector; los botones primarios van en tinta negra.

STORY: El docente entiende en un vistazo dónde está (el código y el nombre de la norma forman el titular, sin rótulos encima), ve el porcentaje y el estado en la columna derecha con su desglose C/P/NC/NA/sin respuesta, marca un ítem con un clic en el segmentado y ve el resumen actualizarse.

FIRST VIEWPORT: Banda roja arriba; cabecera blanca de 64 px con marca, navegación con subrayado rojo en la activa y usuario a la derecha, regla negra debajo. Contenido en retícula de margen numérico (120 px) + cuerpo + columna de resumen (320 px) separada por regla negra vertical. En la lista: número de cláusula rojo colgado a la izquierda, enunciado al centro, segmentado C/P/NC/NA a la derecha. Acción principal (Nueva evaluación) en la cabecera de la página.

FORM: La norma impresa (documentos ISO/IEC), candidata 1 de mi lista ordenada, elegida como IMPECCABLE’S PICK. seed:3e504b25f10c8987

FINISH: unreviewed and undocumented is unfinished; this build ends with the finish review, the verdict, DESIGN.md, and every shipping raster carrying its provenance
