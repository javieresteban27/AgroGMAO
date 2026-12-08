# Equipos (EQ-01 y EQ-07)

Inventario de las máquinas y aperos de la explotación. Está en **Equipos**, en el menú (`/equipos/`).

## pantallas

| Pantalla | Quién |
| --- | --- |
| Listado y ficha | Operario, mecánico y gerente |
| Alta y edición | Gerente |
| Editar observaciones | Mecánico y gerente |

Los permisos se comprueban en el servidor.

## Reglas

- Denominación y familia son obligatorias
- El número de serie es único solo si se informa. Si se deja vacío, se guarda como nulo.
- Solo se ofrecen las familias activas. Al editar, el equipo puede conservar la suya aunque esté desactivada.
- Los campos obligatorios se validan en el navegador y en el servidor.

## Pendiente

- Búsqueda, filtros y tarjetas en el móvil (EQ-02).
- Estados operativos (EQ-03).
- Baja y reactivación (EQ-04).