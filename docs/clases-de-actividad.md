# Clases de actividad y tarifas (CF-02)

Cada clase de actividad tiene un nombre y una tarifa por hora. Se usarán para valorar las horas que se imputen.

## Quién puede gestionarlas

Solo el gerente, desde el menú **Tarifas**.

## Reglas

- El nombre es único, sin distinguir mayúsculas y minúsculas.
- La tarifa tiene que ser mayor o igual que 0.
- Las clases no se borran, se desactivan. Las desactivadas salen al final de la lista y se pueden volver a activar.
- Los importes se muestran en la moneda configurada en los datos de la explotación. Cambiar la moneda no convierte las tarifas.

## Clases precargadas

| Clase | Tarifa por hora |
| --- | --- |
| Taller | 20,00 |
| Extras | 25,00 |
| Nocturnas | 30,00 |

Son valores de partida y el gerente puede cambiarlos.

## Pendiente

- Congelar la tarifa en cada imputación (RN-02), previsto para H3.
- Guardar el historial de cambios de tarifa en el registro de actividad, cuando exista.