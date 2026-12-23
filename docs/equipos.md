# Equipos (EQ-01, EQ-03, EQ-04 y EQ-07)

Inventario de las máquinas y aperos de la explotación. Está en **Equipos**, en el menú (`/equipos/`).

## Pantallas

| Pantalla | Quién |
| --- | --- |
| Listado y ficha | Operario, mecánico y gerente |
| Alta y edición | Gerente |
| Editar observaciones | Mecánico y gerente |
| Dar de baja y reactivar | Gerente |

Los permisos se comprueban en el servidor.

## Reglas

- Denominación y familia son obligatorias
- El número de serie es único solo si se informa. Si se deja vacío, se guarda como nulo.
- Solo se ofrecen las familias activas. Al editar, el equipo puede conservar la suya aunque esté desactivada.
- Los campos obligatorios se validan en el navegador y en el servidor.

## Estados (EQ-03)

Cada equipo está en uno de estos estados, y se ve con color y con texto, nunca solo con color:

| Estado | Texto | Color |
| --- | --- | --- |
| `activo` | Activo | Verde |
| `en_reparacion` | En reparación | Amarillo |
| `baja` | De baja | Gris |

- Se muestra en el listado y en la ficha, para los tres perfiles.
- Se llama `en_reparacion` y no `en_taller` para no confundirlo con un taller externo.
- La baja y la reactivación son manuales (EQ-04). El cambio automático llega con las órdenes de trabajo (OT-08, RN-10, hito H3).
- El badge es la plantilla `equipos/_estado.html`, reutilizada en el listado y la ficha.

## Baja y reactivación (EQ-04)

- La baja es lógica: el equipo no se borra, pasa a 'De baja' y se guarda la fecha (RN-05).
- Pide confirmación antes de aplicarse.
- Al reactivarlo vuelve a 'Activo' y se borra la fecha de baja.
- Impedir incidencias en un equipo de baja queda para H3.

## Pendiente

- Búsqueda, filtros y tarjetas en el móvil (EQ-02).
- Cambio automático del estado por las órdenes de trabajo (OT-08, hito H3).