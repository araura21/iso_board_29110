# Reportes de avance

## Reporte N.º 1

- Periodo: 25 de noviembre al 7 de diciembre de 2026 (sprints 1, 2 y parte del 3).
- Elaborado por: Zaith Manangón (I1, GP), el 7 de diciembre de 2026.
- Fuente: fechas planificadas del [backlog](../05-backlog/backlog.md); fechas reales del historial de commits del repositorio en GitHub (primer commit con el código de la historia). No se emitieron reportes separados al cierre de los sprints 1 y 2 (28 nov y 3 dic), como preveía el [cronograma](../05-backlog/cronograma.md); este reporte cubre ambos.

### Avance por historia

Desviación en días respecto de la fecha límite (positiva = retraso).

| Historia | Resp. | Planificado | Real (commit) | Desviación | Estado al 7 dic |
|---|---|---|---|---|---|
| HU-01 Proyecto base y README | I3 | 25 nov | Repositorio: 25 nov; proyecto Django: 5 dic (creado por I4) | +10 | Integrada en `main` |
| HU-02 Modelo de datos | I2 | 26 nov | 5 dic (hecha por I4) | +9 | Integrada en `main` |
| HU-03 Inicio de sesión por rol | I4 | 27 nov | 5 dic | +8 | Integrada en `main` |
| HU-04 Partes por tipo de documento | I3 | 28 nov | 6 dic | +8 | Integrada en `main` |
| HU-08 Importador YAML | I1 | 28 nov | 7 dic | +9 | En revisión (PR #4) |
| HU-11 Registrar organización | I1 | 28 nov | 7 dic | +9 | En revisión (PR #4) |
| HU-15 Cálculo del porcentaje | I4 | 28 nov | 5 dic | +7 | Integrada en `main` |
| HU-16 Estado de aplicación | I4 | 28 nov | 5 dic | +7 | Integrada en `main` |
| HU-09 Ficha de la norma | I3 | 29 nov | 6 dic | +7 | Integrada en `main` |
| HU-12 Lista por proceso, actividad y tarea | I1 | 29 nov | 7 dic | +8 | En revisión (PR #4) |
| HU-05 Guía por capítulos | I3 | 30 nov | 6 dic | +6 | Integrada en `main` |
| HU-06 Búsqueda | I3 | 30 nov | 6 dic | +6 | Integrada en `main` |
| HU-10 Documento oficial | I3 | 1 dic | 6 dic | +5 | Integrada en `main` |
| HU-13 Marcar ítems | I2 | 1 dic | Sin commits | — | Pendiente |
| HU-17 Tablero | I4 | 2 dic | 5 dic | +3 | Integrada en `main`; falta integrar con HU-13 |
| HU-14 Evidencias | I2 | 3 dic | Sin commits | — | Pendiente |
| HU-18 Brechas y acciones de mejora | I1 | 3 dic | 7 dic | +4 | En revisión (PR #4) |
| HU-23 Fichas y listas (14 partes) | Todos | 3 dic | 5 a 7 dic | +2 a +4 | En progreso: 10 de 14 partes en borrador; faltan 3-2, 4-1, 5-1-1 y 5-1-3 (I2) |
| HU-07 Mapa | I3 | 4 dic | 6 dic | +2 | Integrada en `main` |
| HU-22 Usuarios y roles | I1 | 4 dic | 7 dic | +3 | En revisión (PR #4) |
| HU-19 Historial | I4 | 5 dic | 5 dic | 0 | Integrada en `main` |
| HU-20 Exportar PDF y hoja de cálculo | I4 | 5 dic | 5 dic | 0 | Integrada en `main` |
| HU-21 Administrar contenido | I2 | 5 dic | Sin commits | — | Pendiente |
| HU-24 Rendimiento y accesibilidad | I3 | 6 dic | Sin commits | — | Pendiente |
| HU-26 Evaluación de ejemplo | I4 | 6 dic | Sin commits | — | Pendiente (depende de HU-13) |
| HU-28 Despliegue | I2 | 6 dic | Sin commits | — | Pendiente |
| HU-25 Manuales y mantenimiento | I1 | 7 dic | Sin commits | — | Pendiente (depende de HU-28) |
| HU-27 Informe técnico | I1 | 7 dic | Sin commits | — | Pendiente |
| HU-29 Evidencias y presentación | Todos | 8 dic | — | — | Pendiente |

Resumen: el código empezó el 5 de diciembre, con 7 a 10 días de retraso sobre el sprint 1. Desde entonces el equipo recuperó buena parte de M1, M2, M3 y M5 en tres días. El mayor riesgo para aprobar es M4: HU-13 (marcar ítems) y HU-14 (evidencias) no tienen avances en el repositorio, y de HU-13 dependen la integración del tablero (HU-17) y la evaluación de ejemplo (HU-26).

### Acciones correctivas

| Problema | Acción | Responsable | Fecha | Estado |
|---|---|---|---|---|
| Retraso general sobre el cronograma | Acelerar las historias pendientes y no descuidar la documentación (acta N.º 5) | Equipo | 6 dic | En curso |
| Historias base sin avance en su fecha (HU-01, HU-02) | I4 creó la base del proyecto y el modelo de datos | I4 | 5 dic | Cerrada |
| M4 sin avances (HU-13, HU-14) | Por definir por el equipo | | | Abierta |

### Respaldo del repositorio

| Fecha | Medio | Responsable |
|---|---|---|
| Continuo desde el 25 nov | Repositorio remoto en GitHub (`araura21/iso_board_29110`) | Equipo |

La copia adicional periódica que prevé el [plan](02-plan-del-proyecto.md) (ZIP o `git bundle`) no se ha registrado.

## Reporte N.º 2

- Periodo: corte del sprint 2, al 3 de diciembre de 2026.
- Elaborado por: Zaith Manangón (I1, GP), el 3 de diciembre de 2026.

### Avance

Al cierre del sprint 2 el aplicativo queda completo en funcionalidad: módulos M1 a M7 implementados e integrados en `main`, con las 14 partes de la familia cargadas desde YAML.

| Módulo | Historias | Estado |
|---|---|---|
| E0. Base | HU-01, HU-02, HU-03 | Terminado |
| M1. Biblioteca | HU-04, HU-05, HU-06, HU-07 | Terminado |
| M2 y M3. Fichas y acceso | HU-08, HU-09, HU-10, HU-23 | Terminado |
| M4. Lista de verificación | HU-11, HU-12, HU-13, HU-14 | Terminado |
| M5. Tablero | HU-15 a HU-19 | Terminado |
| M6 y M7. Reportes y administración | HU-20, HU-21, HU-22 | Terminado |
| Cierre | HU-24 a HU-29 | Pendiente para el sprint 3 |

### Acciones correctivas

| Problema | Acción | Responsable | Fecha | Estado |
|---|---|---|---|---|
| M4 sin avances en el reporte N.º 1 (HU-13, HU-14) | I2 implementa el marcado de ítems y las evidencias; I4 integra el tablero con las respuestas reales | I2, I4 | 3 dic | Cerrada |
| La interfaz no transmite una identidad visual propia y la lista de verificación es poco legible | Registrar la solicitud de cambio [SC-01](05-solicitudes-de-cambio.md) para rediseñar la interfaz en el sprint 3 | I1 | 3 dic | Cerrada (SC-01 aceptada) |

### Respaldo del repositorio

| Fecha | Medio | Responsable |
|---|---|---|
| 3 dic | Repositorio remoto en GitHub (`araura21/iso_board_29110`) | Equipo |

## Reporte N.º 3 (final)

- Periodo: sprint 3, del 4 al 8 de diciembre de 2026.
- Elaborado por: Zaith Manangón (I1, GP), el 8 de diciembre de 2026.

### Avance

| Historia | Resp. | Estado al 8 dic |
|---|---|---|
| HU-24 Rediseño visual, rendimiento y accesibilidad («La norma impresa», SC-01) | I1, I3 | Terminada |
| HU-25 Manuales y documento de mantenimiento | I1 | Terminada; manual de usuario 1.1 con las nuevas pantallas y URL del despliegue |
| HU-26 Evaluación de la organización de ejemplo | I4 | Terminada |
| HU-27 Informe técnico | I1 | Terminada; figuras actualizadas con la nueva interfaz |
| HU-28 Despliegue | I2 | Terminada: <https://mattariell.pythonanywhere.com/cuentas/ingresar/> (PythonAnywhere) |
| HU-29 Evidencias y presentación | Todos | Terminada |

Resumen: se cumplió el alcance de M1 a M7 y se aplicó el rediseño aprobado en SC-01 sin cambiar la lógica de cálculo ni los estados. El sistema queda desplegado con usuario de prueba para el docente, entregado por el canal de la actividad.

### Acciones correctivas

| Problema | Acción | Responsable | Fecha | Estado |
|---|---|---|---|---|
| Manuales e informe sin URL pública | Agregar la URL del despliegue al terminar HU-28 | I1 | 8 dic | Cerrada |

### Respaldo del repositorio

| Fecha | Medio | Responsable |
|---|---|---|
| 8 dic | Repositorio remoto en GitHub y etiqueta `v1.0` | Equipo |
