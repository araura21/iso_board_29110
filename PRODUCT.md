# Product

<!-- impeccable:product-schema 1 -->

## Platform

web

## Users

- **Primario: el docente** de Aseguramiento de la Calidad del Software (ESPE), que actúa como cliente. Recorre la aplicación durante la demo de 10 minutos y después con un usuario de prueba para calificarla contra la rúbrica. Necesita entender en segundos qué hace cada pantalla y verificar que el cálculo y los estados son correctos.
- **Evaluador** de una entidad muy pequeña (VSE): registra organizaciones, marca ítems (C, P, NC, NA), adjunta evidencias y registra acciones de mejora.
- **Consultor**: solo lectura de fichas, listas y tableros.
- **Administrador**: gestiona usuarios, roles y el catálogo desde el panel de Django.

## Product Purpose

Reunir en un solo lugar las 14 partes de la familia ISO/IEC 29110 (fichas propias, acceso al documento oficial, mapa) y medir cuánto aplica una organización cada norma con listas de verificación por proceso, actividad y tarea, un porcentaje de cumplimiento y un estado de aplicación. Éxito: el docente comprueba los módulos M1 a M5 sin explicación adicional y el número del tablero coincide con la fórmula de la guía.

## Positioning

Es a la vez guía de lectura de la familia 29110 y herramienta de autoevaluación: la misma norma que se lee en la ficha se evalúa en su lista, y la brecha vuelve a la tarea concreta de la norma.

## Operating Context

- Demo en vivo en proyector y revisión posterior del docente en su navegador de escritorio.
- Uso real esperado: sesiones de evaluación largas recorriendo listas de 70 o más tareas.
- Productos exportados: reportes PDF y hoja de cálculo.

## Capabilities and Constraints

- Django 5.2 con plantillas, Bootstrap 5.3 por CDN, HTMX 2 para marcar ítems sin recargar y Chart.js 4 para los gráficos. Monolito en tres capas: vistas y plantillas no calculan porcentajes ni estados.
- Fórmula: Cumplimiento = (C + 0,5 × P) / (T − NA) × 100; estados No iniciado, En inicio, En progreso, Casi conforme y Conforme.
- Códigos de proceso tal como vienen en los YAML (por ejemplo PM y SI en 5-1-2, GP e IS en otras); no fijarlos en la interfaz.
- Interfaz y textos en español (es-EC).
- Derechos de autor: paráfrasis propia; no se redistribuyen documentos de pago; cada enlace oficial indica acceso gratuito, de pago o institucional.

## Brand Commitments

- Identidad propia de iso_board_29110 (decisión del equipo, 13 dic 2026). La ESPE se menciona solo como proyecto académico, sin usar su logo ni sus colores institucionales en la aplicación.

## Evidence on Hand

- Contenido real de las 14 partes en `contenido/iso-29110/*.yaml`.
- No hay testimonios, clientes ni métricas de uso; no inventarlos.

## Product Principles

1. El número se explica solo: todo porcentaje muestra de dónde sale (conteos C, P, NC, NA, sin respuesta).
2. De la lectura a la evaluación en pocos clics: marcar un ítem en menos de 3 clics desde la ficha.
3. La norma manda: la interfaz respeta la jerarquía proceso, actividad y tarea de cada parte.
4. Honestidad sobre el contenido: los borradores y el tipo de acceso se muestran tal cual.

## Accessibility & Inclusion

- Contraste legible, textos alternativos y navegación completa con teclado (RNF del proyecto).
- Ficha y lista cargan en menos de 2 s.
