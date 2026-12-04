# Cambio y restablecimiento de contraseña (US-04)

## Cambiar la propia

Cualquier usuario la cambia desde **Cambiar contraseña**, en el menú. Se pide la actual y la nueva dos veces. La nueva debe ser distinta de la actual y cumplir las reglas de Django, con un mínimo de 8 caracteres.

## Contraseña temporal

La contraseña inicial de un usuario y la que restablece el gerente son temporales (campo `contrasena_temporal`). Mientras lo sea, `ContrasenaTemporalMiddleware`redirige cualquier pantalla a la de cambio; solo se puede cambiarla o salir.

## Restablecer la de otro
El gerente usa **Restablecer contraseña** en la lista de usuarios. El usuario pierde las sesiones que tuviera abiertas.

- La propia no se restablece: se cambia desde el menú.
- Un gerente no puede restablecer la de un superusuario.

## Sin recuperación por correo

En Fase 1 no hay recuperación por correo, para no depender de un servidor de correo (queda para Fase 2, F2-07).