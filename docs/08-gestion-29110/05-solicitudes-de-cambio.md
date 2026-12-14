# Solicitudes de cambio

Estados: propuesta, evaluada, aceptada (o rechazada).

| ID | Fecha | Solicitante | Descripción | Impacto evaluado | Estado | Decidido por |
|---|---|---|---|---|---|---|
| SC-01 | 2026-12-06 | Andrea Raura (I4) | Separar el código en `backend/` y `frontend/` (commit `7994bb9`) | Reubicación de archivos; se actualizaron configuración, README, arquitectura y trazabilidad | Aceptada: fusionada en `main` (PR #1) | Fusionó: Andrea Raura |
| SC-02 | 2026-12-07 | Zaith Manangón (I1) | El importador avisa, sin rechazar, cuando una norma vinculada aún no tiene YAML (`c3ca378`) | Permite redactar fichas en paralelo; se añadió la regla en la carga de contenido | Aceptada: fusionada en `main` (PR #4) | Fusionó: Andrea Raura |
| SC-03 | 2026-12-07 | Zaith Manangón (I1) | Campos opcionales `tipo_nombre` y `tipo_orden` en el YAML para nombrar y ordenar los grupos (`ba2472d`) | Amplía el formato de carga sin afectar los YAML existentes; documentado en la carga de contenido | Aceptada: fusionada en `main` (PR #4) | Fusionó: Andrea Raura |
| SC-04 | 2026-12-08 | Andrea Raura (I4) | Cargar 29110-5-1-2 en su edición 2025 en lugar de la de 2011 que indica la guía (`f086017`) | Modifica la decisión P-17. La lista pasa a 72 tareas; la equivalencia con los 13 ítems mínimos de la guía está en [listas de verificación](../04-contenido/listas-verificacion.md) | Aceptada: fusionada en `main` (PR #8) | Fusionó: Zaith Manangón |
| SC-05 | 2026-12-13 | Zaith Manangón (I1) | Rediseño visual de la interfaz (`6cb9cdb`) | Cambia plantillas y estilos, no el cálculo; se rehicieron las capturas, el manual de usuario y el informe técnico | Aceptada: fusionada en `main` (PR #10) | Fusionó: Matías Lugmaña |

Registro elaborado el 14 de diciembre de 2026 a partir del historial de commits, después de integrados los cambios. "Solicitante" es el autor del commit. La aprobación del cliente, prevista en el [plan del proyecto](02-plan-del-proyecto.md), está pendiente para las cinco solicitudes.
