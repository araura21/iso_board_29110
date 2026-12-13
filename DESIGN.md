---
name: iso_board_29110
description: Biblioteca y evaluación de la familia ISO/IEC 29110, compuesta como una norma impresa.
colors:
  tinta: "#111418"
  papel: "#ffffff"
  rojo-cubierta: "#d52b1e"
  azul-norma: "#1f4e8c"
  regla: "#e3e6ea"
  gris: "#4a525c"
  gris-claro: "#f4f5f7"
  valor-cumple: "#1b6b3a"
  valor-parcial: "#e0a526"
  valor-no-cumple: "#b42318"
  valor-no-aplica: "#5b6470"
typography:
  display:
    fontFamily: "Archivo, system-ui, sans-serif"
    fontSize: "clamp(1.75rem, 1.2rem + 1.6vw, 2.5rem)"
    fontWeight: 700
    lineHeight: 1.15
    letterSpacing: "-0.02em"
  cifra:
    fontFamily: "Archivo, system-ui, sans-serif"
    fontSize: "3.5rem"
    fontWeight: 700
    lineHeight: 1
    letterSpacing: "-0.035em"
  title:
    fontFamily: "Archivo, system-ui, sans-serif"
    fontSize: "1.375rem"
    fontWeight: 700
    lineHeight: 1.15
    letterSpacing: "-0.02em"
  body:
    fontFamily: "Archivo, system-ui, sans-serif"
    fontSize: "1rem"
    fontWeight: 400
    lineHeight: 1.5
  label:
    fontFamily: "Archivo, system-ui, sans-serif"
    fontSize: "0.75rem"
    fontWeight: 700
    letterSpacing: "0.04em"
rounded:
  none: "0"
spacing:
  regla: "1px"
  banda: "8px"
  columna-resultado: "300px"
components:
  button-primary:
    backgroundColor: "{colors.tinta}"
    textColor: "{colors.papel}"
    rounded: "{rounded.none}"
    padding: "0.5rem 1rem"
  button-primary-hover:
    backgroundColor: "{colors.rojo-cubierta}"
    textColor: "{colors.papel}"
  button-secondary:
    backgroundColor: "{colors.papel}"
    textColor: "{colors.tinta}"
    rounded: "{rounded.none}"
    padding: "0.5rem 1rem"
  button-secondary-hover:
    backgroundColor: "{colors.tinta}"
    textColor: "{colors.papel}"
  segmento-cumple:
    backgroundColor: "{colors.valor-cumple}"
    textColor: "{colors.papel}"
    height: "2.25rem"
    width: "3rem"
  segmento-parcial:
    backgroundColor: "{colors.valor-parcial}"
    textColor: "{colors.tinta}"
  segmento-no-cumple:
    backgroundColor: "{colors.valor-no-cumple}"
    textColor: "{colors.papel}"
  segmento-no-aplica:
    backgroundColor: "{colors.valor-no-aplica}"
    textColor: "{colors.papel}"
---

# Design System: iso_board_29110

## Overview

**Creative North Star: "La norma impresa"**

La aplicación se lee como la propia norma ISO/IEC: una página blanca con una banda roja de cubierta en el borde superior, tinta casi negra, reglas de 1 px que separan secciones y códigos de cláusula colgados en rojo a la izquierda. Cada pantalla es una cláusula: el código de la norma o del ítem forma parte del titular y la conformidad se alinea a su lado.

Es una herramienta de trabajo (modo Operate) pensada para un docente que la recorre en un proyector y después en su escritorio. La densidad es de documento técnico, no de panel SaaS: no hay tarjetas con sombra, ni radios, ni mosaicos de indicadores. Todo número muestra de dónde sale, con su libro de cifras (C, P, NC, NA, sin respuesta, brechas).

**Key Characteristics:**
- Papel blanco puro, tinta #111418 y banda roja #D52B1E de 8 px.
- Una sola familia, Archivo, autoalojada.
- Cero radio en todo: botones, campos, insignias y controles.
- Color de estado solo donde significa algo: los cuatro valores de respuesta y los estados de aplicación.

## Colors

Neutros de imprenta con un rojo de cubierta y un azul de norma; los colores de valor se reservan para el cumplimiento.

### Primary
- **Rojo de cubierta** (#d52b1e): banda superior, subrayado de la sección activa del menú, códigos de norma, apartado e ítem, hover del botón primario.

### Secondary
- **Azul de norma** (#1f4e8c): enlaces, anillo de foco, barras de los gráficos y la insignia "Casi conforme" y "Institucional".

### Tertiary
- **Valores de respuesta**: Cumple #1b6b3a, Cumple parcialmente #e0a526 (con texto en tinta), No cumple #b42318, No aplica #5b6470. Se usan en el control segmentado seleccionado, las insignias, la barra de proporción y el gráfico circular, siempre en ese orden.

### Neutral
- **Tinta** (#111418): texto, bordes de controles, reglas mayores entre secciones, botón primario.
- **Papel** (#ffffff): fondo único de toda la aplicación.
- **Regla** (#e3e6ea): reglas menores entre filas y en los libros de cifras.
- **Gris** (#4a525c): texto secundario (bajadas, metadatos, leyendas); 8:1 sobre papel.
- **Gris claro** (#f4f5f7): hover de filas y de controles.

### Named Rules
**La regla del color con significado.** El color saturado solo aparece para un valor de respuesta, un estado de aplicación o el rojo de cubierta. Nada decorativo lleva color.

## Typography

**Display Font:** Archivo (con system-ui)
**Body Font:** Archivo (con system-ui)

**Character:** Una grotesca de trabajo, compacta en 700 con tracking negativo para titulares y neutra en 400 para leer enunciados largos; cifras tabulares en todas las tablas.

### Hierarchy
- **Display** (700, clamp(1.75rem → 2.5rem), 1.15, −0.02em): titular de página; el código de la norma va dentro, en rojo.
- **Cifra** (700, 3.5rem, 1, −0.035em): porcentaje de cumplimiento en la columna de resultado y en los tableros.
- **Title** (700, 1.375rem): procesos de la lista, grupos de la biblioteca.
- **Body** (400, 1rem, 1.5): enunciados de ítems, fichas; medida máxima 72–75ch.
- **Label** (700, 0.75rem, 0.04em, mayúsculas): insignias de estado y valor; tipo de apartado.

### Named Rules
**La regla sin rótulos.** Nunca un rótulo pequeño sobre un titular. El código y el nombre forman el titular; el contexto va en la bajada, debajo.

## Layout

Contenedor de Bootstrap; titular con regla negra inferior y acciones alineadas a la derecha. Las pantallas de evaluación usan la "cláusula": cuerpo flexible + columna de resultado de 300 px separada por una regla negra vertical, fija al desplazarse (desde 992 px). Las filas de ítems tienen el código colgado en una columna de 6,5 rem. Debajo de 768 px las tablas de ítems y de brechas se apilan por fila. Más aire arriba de cada proceso (2,25 rem) que debajo.

## Elevation & Depth

Sistema plano, sin sombras. La profundidad se expresa solo con reglas: negra de 1 px entre secciones mayores, gris de 1 px entre filas.

### Named Rules
**La regla del papel.** Ninguna superficie se eleva. Si algo necesita separarse, lleva una regla.

## Shapes

Radio cero en todo. Bordes de 1 px en tinta para controles; la banda de 8 px es la única franja gruesa. El único ícono es una cruz SVG de trazo 1,75 con terminales cuadrados.

## Components

### Buttons
- **Shape:** rectángulo, radio 0.
- **Primary:** fondo tinta, texto blanco, 0,5 rem × 1 rem, peso 600.
- **Hover / Focus:** el primario pasa a rojo de cubierta; foco con contorno azul de 3 px desplazado 2 px.
- **Secondary:** fondo papel, borde y texto tinta; en hover se invierte a tinta.

### Chips
- **Style:** insignias rectangulares en mayúsculas, 0.75 rem, con el color del valor o del estado (En progreso en ámbar con texto tinta).

### Cards / Containers
- **Corner Style:** sin radio. Las "tarjetas" de Bootstrap se reducen a secciones con una regla negra superior, sin fondo, sin borde lateral y sin sombra.

### Inputs / Fields
- **Style:** borde gris oscuro #8a9199 de 1 px, radio 0, fondo papel.
- **Focus:** borde azul y halo azul de 3 px al 20 %.
- **Archivo:** el input nativo queda oculto y enfocable; un botón secundario "Elegir archivo" y una línea de estado en español.

### Navigation
- Cabecera blanca de 64 px bajo la banda roja; marca "iso_board·29110" con el punto en rojo; enlaces en tinta con subrayado rojo de 3 px en la sección activa; regla negra inferior. En móvil, menú plegable con botón de borde tinta.

### Control segmentado C / P / NC / NA
Cuatro celdas de 3 rem × 2,25 rem con borde tinta y separadores de 1 px; la seleccionada se rellena con el color de su valor; una quinta celda con la cruz SVG quita la respuesta. Se envía por HTMX y el resumen de la columna derecha se actualiza fuera de banda.

### Libro de cifras
Lista `dl` con reglas grises: etiqueta a la izquierda, valor en negrita tabular a la derecha, con un cuadro de color de 0,7 rem para cada valor de respuesta y una barra de proporción de 6 px encima. En los tableros se reparte en dos pares por fila.

## Do's and Don'ts

### Do:
- **Do** poner el código de norma, apartado o ítem en rojo #d52b1e dentro del titular o colgado a la izquierda.
- **Do** acompañar todo porcentaje con su libro de cifras.
- **Do** usar reglas de 1 px (negra entre secciones, #e3e6ea entre filas) en lugar de cajas.
- **Do** mantener una sola regla negra entre el titular y la sección que lo sigue.

### Don't:
- **Don't** usar radios, sombras ni fondos de tarjeta.
- **Don't** poner un rótulo o eyebrow encima de un titular.
- **Don't** construir filas de mosaicos de indicadores (número grande + etiqueta) como en un panel SaaS.
- **Don't** usar caracteres Unicode (×, ←, →) como íconos.
- **Don't** usar color saturado fuera de los valores de respuesta, los estados y el rojo de cubierta.
