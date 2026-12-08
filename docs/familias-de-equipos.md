# Familias de equipos (CF-03)

Cada equipo pertenece a una familia. Las familias sirven para organizar los equipos y, más adelante, las hojas de ruta, los síntomas y los repuestos compatibles.

## Pantallas

Solo para el gerente, en **Familias** (`/equipos/familias/`):

- Lista con el número de equipos de cada familia. Las desactivadas salen al final.
- Alta y edición. No se admiten dos nombres que solo cambien en mayúsculas.
- Desactivación, desmarcando **Activa**.

Las familias no se borran: se desactivan. Además, la base de datos impide borrar una familia que tenga equipos.

## Familias precargadas

Las crea la migración `equipos/migrations/0002_familias_precargadas.py`: apero de labranza, cosechadora, empacadora, pulverizador, remolque, sembradora y tractor.

Los elementos de engrase no son una familia de equipos, así que no se precargan.

Son provisionales hasta contrastarlas en la entrevista familiar. Si cambian, se añaden o se desactivan desde la propia pantalla.

## Pendiente

Al hacer el alta de equipos (EQ-01), ofrecer solo las familias activas.