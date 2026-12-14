# Backlog

Plazo: 25 de noviembre al 8 de diciembre de 2026. Fechas por día y dependencias en el [cronograma](cronograma.md); I1 es Zaith Manangón, I2 Matías Lugmaña, I3 Alexander Villacres e I4 Andrea Raura ([roles](../08-gestion-29110/02-plan-del-proyecto.md)).

Puntos: estimación relativa (1, 2, 3, 5, 8). Responsable y estado se actualizan durante el proyecto.

Definición de terminado: código en `main` mediante pull request revisado por otro integrante, pruebas en verde, criterios de aceptación cumplidos y [trazabilidad](../01-requisitos/trazabilidad.md) actualizada.

## E0. Base del proyecto

| ID | Historia o tarea | Criterios de aceptación | Pts | Resp. | Sprint | Fecha límite | Estado |
|---|---|---|---|---|---|---|---|
| HU-01 | Crear proyecto, repositorio en GitHub y README de instalación | Otro integrante lo ejecuta siguiendo el README | 2 | I3 | 1 | 25 nov | Terminada (base creada por I4, PR #1; instalación con el README verificada por I1 el 7 dic) |
| HU-02 | Crear el modelo de datos y las migraciones (I4 apoya con usuario y roles) | Incluye todas las entidades y campos del [modelo](../03-base-de-datos/modelo-datos.md), con usuario personalizado en la primera migración; los datos persisten | 5 | I2 | 1 | 26 nov | Terminada (hecha por I4, PR #1) |
| HU-03 | Como usuario quiero iniciar sesión según mi rol | Contraseña cifrada; el consultor no puede editar | 3 | I4 | 1 | 27 nov | Terminada (PR #1) |

## M1. Biblioteca

| ID | Historia | Criterios de aceptación | Pts | Resp. | Sprint | Fecha límite | Estado |
|---|---|---|---|---|---|---|---|
| HU-04 | Ver las partes agrupadas por tipo de documento | RF-01 | 3 | I3 | 1 | 28 nov | Terminada (PR #2) |
| HU-05 | Recorrer la guía por capítulos desde un índice general | Índice, anterior y siguiente | 3 | I3 | 2 | 30 nov | Terminada (PR #2) |
| HU-06 | Buscar normas por palabra clave | Busca en código, título e introducción | 2 | I3 | 2 | 30 nov | Terminada (PR #2) |
| HU-07 | Navegar desde el mapa gráfico a cada ficha | RF-03 | 5 | I3 | 3 | 4 dic | Terminada (PR #2) |

## M2 y M3. Fichas y acceso

| ID | Historia | Criterios de aceptación | Pts | Resp. | Sprint | Fecha límite | Estado |
|---|---|---|---|---|---|---|---|
| HU-08 | Importar el contenido de las normas desde YAML | Cumple las [reglas del importador](../03-base-de-datos/carga-contenido.md) | 5 | I1 | 1 | 28 nov | Terminada (PR #4) |
| HU-09 | Consultar la ficha completa de una norma | Todos los campos de M2 y fuentes; espacio para el enlace a la lista | 3 | I3 | 2 | 29 nov | Terminada (PR #2; el enlace a la lista se conectó en PR #4) |
| HU-23 | Investigar y redactar las 14 fichas y listas | [Tabla de carga](../04-contenido/familia-29110.md) completa | 8 | Todos | 1 y 2 | 3 dic | En revisión: 12 de 14 partes en `main` (I1: 1-1, 1-2, 2-1, 3-1; I2: 3-2, 4-1, 5-1-1, 5-1-3; I3: 5-1-4, 5-3, 5-4, 5-6-1). 5-1-2 (72 tareas, edición 2025) y 5-6-2 (70 tareas, edición 2014) de I4 completas en la rama de I4, con acceso gratuito por el INEN; pasa a Terminada al integrar ese pull request |
| HU-10 | Descargar o consultar el documento oficial | RF-04 | 2 | I3 | 2 | 1 dic | Terminada (PR #2) |

Reparto de HU-23. Las introducciones se entregan el 1 de diciembre y las listas el 3. I4 tiene menos partes porque la lista de 5-1-2 debe incluir todas las tareas de la norma.

| Integrante | Partes | Cantidad |
|---|---|---|
| I1 | 1-1, 1-2, 2-1, 3-1 | 4 |
| I2 | 3-2, 4-1, 5-1-1, 5-1-3 | 4 |
| I3 | 5-1-4, 5-3, 5-4, 5-6-1 | 4 |
| I4 | 5-1-2, 5-6-2 | 2 |

## M4. Lista de verificación

| ID | Historia | Criterios de aceptación | Pts | Resp. | Sprint | Fecha límite | Estado |
|---|---|---|---|---|---|---|---|
| HU-11 | Registrar una organización o proyecto | RF-05 | 2 | I1 | 1 | 28 nov | Terminada (PR #4) |
| HU-12 | Ver la lista de una norma por proceso, actividad y tarea | RF-06 | 3 | I1 | 2 | 29 nov | Terminada (PR #4) |
| HU-13 | Marcar cada ítem desde la ficha | RF-07 y RNF-01 | 5 | I2 | 2 | 1 dic | Terminada (PR #6) |
| HU-14 | Adjuntar evidencias, observación, responsable y fecha | RF-08 | 5 | I2 | 2 | 3 dic | Terminada (PR #6) |

## M5. Tablero

| ID | Historia | Criterios de aceptación | Pts | Resp. | Sprint | Fecha límite | Estado |
|---|---|---|---|---|---|---|---|
| HU-15 | Calcular el porcentaje por norma, proceso y organización | RN-01, pruebas unitarias | 3 | I4 | 1 | 28 nov | Terminada (PR #1) |
| HU-16 | Asignar el estado de aplicación | RN-02, pruebas unitarias | 2 | I4 | 1 | 28 nov | Terminada (PR #1) |
| HU-17 | Ver tablero con indicadores y gráficos | RF-11; integrado con respuestas reales | 5 | I4 | 2 | 2 dic | Terminada (PR #1 y #6); tablero integrado con las respuestas reales de HU-13 |
| HU-18 | Listar brechas y registrar acciones de mejora | RF-12 | 3 | I1 | 2 | 3 dic | Terminada (PR #4) |
| HU-19 | Comparar evaluaciones en el tiempo | RF-14 | 3 | I4 | 3 | 5 dic | Terminada (PR #1) |

## M6 y M7. Reportes y administración

| ID | Historia | Criterios de aceptación | Pts | Resp. | Sprint | Fecha límite | Estado |
|---|---|---|---|---|---|---|---|
| HU-20 | Exportar el estado a PDF y hoja de cálculo | Incluye fecha y responsable | 5 | I4 | 3 | 5 dic | Terminada (PR #1) |
| HU-21 | Administrar familias, normas, apartados e ítems | Se registra una familia nueva sin tocar código | 5 | I2 | 3 | 5 dic | Terminada (PR #6) |
| HU-22 | Administrar usuarios y roles | Solo el administrador | 2 | I1 | 3 | 4 dic | Terminada (PR #4) |

## Cierre

| ID | Tarea | Criterios de aceptación | Pts | Resp. | Sprint | Fecha límite | Estado |
|---|---|---|---|---|---|---|---|
| HU-24 | Verificar rendimiento y accesibilidad | RNF-04 y RNF-07 | 3 | I3 | 3 | 6 dic | Pendiente |
| HU-25 | Manuales de usuario y técnico y [documento de mantenimiento](../09-entrega/documento-mantenimiento.md) (I2 revisa la parte técnica); instalación en otro equipo | RNF-06, IS.6.1 | 3 | I1 | 3 | 7 dic | Terminada; URL de HU-28 agregada al manual técnico y al documento de mantenimiento |
| HU-26 | Evaluar una organización de ejemplo y generar su reporte | Entregable 6 | 2 | I4 | 3 | 6 dic | Pendiente |
| HU-27 | Informe técnico APA 7 | Entregable 3 | 5 | I1 | 3 | 7 dic | Terminada (PR #4); actualizado el 13 dic con HU-13, HU-14, HU-21, las 14 partes y 153 pruebas. URL de HU-28 en los manuales |
| HU-28 | Desplegar en una URL con almacenamiento persistente y crear el usuario de prueba para el docente | Entregable 2 | 3 | I2 | 3 | 6 dic | Terminada (https://mattariell.pythonanywhere.com/cuentas/ingresar/) |
| HU-29 | Carpeta de evidencias y presentación de 10 minutos | Entregables 4 y 7 | 3 | Todos | 3 | 8 dic | Pendiente |

## Carga por integrante

| Responsable | Sprint 1 | Sprint 2 | Sprint 3 | Puntos propios |
|---|---|---|---|---|
| I1 | 7 | 6 | 10 | 23 |
| I2 | 5 | 10 | 8 | 23 |
| I3 | 5 | 10 | 8 | 23 |
| I4 | 8 | 5 | 10 | 23 |

Los 11 puntos compartidos (HU-23 y HU-29) se reparten entre los cuatro. Total del backlog: 103.

