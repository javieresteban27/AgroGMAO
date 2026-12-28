# Datos explotación (CF-01)

El gerente indica el nombre y la moneda de la explotación en **Explotación**, en el menú (`/explotacion/datos/`).

## Reglas

- Solo el gerente puede verlso y cambiarlos (comprobado en el servidor).
- Hay una instancia de la aplicación por explotación.
- El nombre es obligatorio en el formulario, con un máximo de 40 caracteres.
- La moneda es el euro por defecto.

## Cómo se guardan

En la tabla `Parametro`, como pares clave-valor: `nombre_explotacion` y `moneda`. Se leen y escriben con `explotacion/parametros.py`.

## Cabecera

El context processor `explotacion.context_processors.explotacion` pasa el nombre a todas las plantillas, también a la de entrada. Si no hay nombre guardado, se muestra "AgroGMAO".

## Pendiente

- Logotipo (opcional en el catálogo).
- La moneda se usa al mostrar las [tarifas por hora](clases-de-actividad.md).