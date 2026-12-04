# Gestión de usuarios (US-03)

El gerente da de alta, edita y desactiva usuarios, y les asigna uno o varios perfiles. Está en **Usuarios**, en el menú, y solo es accesible para el perfil de gerente (comprobado en el servidor, ver `docs/roles-y-permisos.md`).

## Qué se puede hacer

- **Ver** la lista de usuarios con su nombre, usuario, perfiles y estado. Los activos van primero.
- **Dar de alta** un usuario con nombre, usuario, uno o varios perfiles y una contraseña inicial.
- **Editar** nombre, usuario y perfiles.
- **Desactivar o reactivar** desmarcando o marcando 'Activo' en la edición.

## Reglas

- **Los usuarios no se borran, se desactivan** (RN-05). No existe ninguna pantalla ni ruta de borrado, y el servidor rechaza una petición de borrado. Un usuario desactivado conserva su historial, desaparece de los desplegables y no puede entrar. Si estaba dentro con la sesión abierta, la pierde en su siguiente petición.
- **Siempre queda al menos un gerente activo.** No se puede desactivar al último gerente ni quitarle su perfil. La regla se comprueba contra la base de datos, y un gerente desactivado no cuenta.
- **Al menos un perfil.** Todo usuario tiene uno o más perfiles, que se suman.
- **Contraseña inicial temporal.** Se valida con las reglas de Django (longitud mínima, que no sea común ni solo números, que no se parezca al usuario) y el usuario queda marcado con `contrasena_temporal`. En la lista aparece la etiqueta 'Contraseña temporal'. Obliga a cambiarla en el primer acceso es la historia (ver `docs/contrasenas.md`).

## Cómo empezar una instalación nueva

El primer usuario se crea desde la consola, con un superusuario, que pasa por todos los permisos:

    docker compose run --rm web python manage.py createsuperuser

Con ese usuario se entra, se abre **Usuarios** y se da de alta el primer gerente. A partir de ahí el superusuario ya no hace falta para el día a día.

## Dónde está en el código

| Pieza | Archivo |
| --- | --- |
| Formularios y regla del último gerente | `cuentas/forms.py` |
| Vistas (lista, alta, edición) | `cuentas/views.py` |
| Rutas | `cuentas/urls.py` |
| Plantillas | `cuentas/templates/cuentas/usuario_lista.html`, `usuario_form.html` |
| Marca de contraseña temporal | campo `contrasena_temporal` de `cuentas.Usuario` |