# Cierre del Sprint 2 'Usuarios y acceso'

Fecha de cierre: 3 de diciembre de 2026 (previsto: 21 de noviembre -  3 de diciembre).

## Resultado

| Tarjeta | Puntos | Estado | PR |
| --- | --- | --- | --- |
| Modelos de H1 a partir del diccionario de datos (#7) | 5 | Hecha | #41 |
| Autenticación con bloqueo temporal, US-01 (#11) | 5 | Hecha | #42 | 
| Roles y permisos con grupos de Django, US-02 (#12) | 5 | Hecha | #43 |
| Gestión de usuarios, US-03 (#13) | 5 | Hecha | #44 |
| Control de sesión, US-06 (#15) | 2 | Hecha | #45 |
| Probar el esqueleto en el sobremesa (viene del Sprint 1, #38) | 1 | Hecha | No requiere |
| Corregir las variables de entorno en Docker (#46) | Sin estimar | Hecha | #47 |
| Actualizar el README (#9) | Sin estimar | Hecha | #48 |

**Velocidad del sprint: 23 puntos completados.**

## Qué queda construido

- Modelos de usuario, parámetros, clases de actividad, familias de equipo y equipos, con trazabilidad (RN-09).
- Acceso con usuario y contraseña. Toda la aplicación exige sesión, con error genérico y bloqueo de 3 minutos tras 3 intentos fallidos (django-axes 9.0.0).
- Perfiles de operario, mecánico y gerente como grupos de Django, acumulables y comprobados en el servidor, con pantalla de permiso denegado.
- Gestión de usuarios para el gerente: alta, edición y desactivación. Los usuarios no se borran y siempre queda un gerente activo.
- Botón 'Salir' siempre visible y caducidad de la sesión tras 2 horas de inactividad (configurable).
- Documentación de autenticación, roles y permisos y gestión de usuarios en `docs/`.
- Corrección de los nombres de las variables de cookies seguras y de minutos de sesión en Docker.
- README actualizado con el estado, la instalación, la configuración y la estructura.

## Calidad

- 85 pruebas, todas correctas.
- Cobertura: 99% (98% de partida; umbral mínimo del 80%).

## Decisiones

- El bloqueo es por usuario y no por IP, porque tras Docker o un proxy varios usuarios pueden compartir IP. Revisar al desplegar en un servidor propio.
- El perfil no es un campo del usuario: sale de los grupos de Django.
- La caducidad de 2 horas queda pendiente de validar en la prueba con usuarios.

## Queda del hito H1

- US-04: cambio y restablecimiento de contraseña (la contraseña temporal ya se marca, pero aún no obliga a cambiarla).
- CF-01 a CF-03 y EQ-01 a EQ-04: pantallas y reglas (los modelos ya están creados).
- DE-06: análisis de código con SonarQube o Qlty.
- Datos de ejemplo provisionales (#10): por decidir si basta con el borrador.

## Retrospectiva

**Ha ido bien**
- Se cumplió con el cambio acordado en el Sprint 1: un pull request por tarjeta.
- Las pruebas y la documentación se han entregado junto a cada función.

**Ha costado**
- Entender Django.

**Cambios para el Sprint 3**
- Ninguno: se mantiene la forma de trabajar.

## Previsto para el Sprint 3

- Lo que queda del hito H1: US-04, CF-01 a CF-03, EQ-01 a EQ-04 y DE-06.
- Riesgos: el tiempo, por los exámenes, y las reglas de negocio.