# AgroGMAO

Sistema de gestión del mantenimiento asistido por ordenador (GMAO) para maquinaria y equipos agrícolas.

> Proyecto en desarrollo. El nombre es provisional.

## Descripción

Las averías de la maquinaria agrícola pueden provocar retrasos y costes importantes durante las campañas. AgroGMAO es una aplicación web que permite gestionar el mantenimiento de una explotación agrícola, con especial atención a la gestión de activos, el mantenimiento preventivo y correctivo, la trazabilidad y el análisis de costes.

Este proyecto es un Trabajo de Fin de Grado (TFG) del Grado en Ingeniería Informática de la Universidad de Burgos.

- **Título del TFG:** GII 26.16 Desarrollo de un sistema de gestión del mantenimiento de maquinaria y equipos agrícolas
- **Autor:** Javier Esteban González
- **Tutor:** David González Asenjo

## Estado del proyecto

En desarrollo el hito H1 (base).

**Disponible**

- Acceso con usuario y contraseña, con bloqueo temporal tras tres intentos fallidos.
- Perfiles de operario, mecánico y gerente, acumulables.
- Gestión de usuarios por el gerente: alta, edición y desactivación.
- Cierre de sesión manual y por inactividad.
- Interfaz adaptada a móvil y ordenador.
- Cambio de contraseña propia, restablecimiento por el gerente y cambio obligatorio de las temporales.
- Gestión de familias de equipos por el gerente, con familias precargadas.
- Alta, ficha y edición de equipos por el gerente, con observaciones editables por el mecánico.
- Estado de cada equipo (activo, en reparación o de baja), visible con color y con texto.
- Baja lógica y reactivación de equipos por el gerente.
- Listado de equipos con búsqueda, filtros por familia y estado, paginación y tarjetas en el móvil.
- Datos de la explotación (nombre y moneda) editables por el gerente, con el nombre en la cabecera.
- Clases de actividad y tarifas por hora (CF-02).

**Previsto**

- Registro de incidencias.
- Órdenes de trabajo de mantenimiento correctivo y preventivo, con tiempo y materiales empleados.
- Planificación de revisiones mediante hojas de ruta asociadas a cada equipo, con descripción y periodicidad.
- Avisos de revisiones pendientes.
- Históricos, listados de costes e incidencias por equipo.
- Perfiles de usuario con distintos permisos.
- Informes.
- Uso cómodo desde el móvil y ordenador, pensado también para personas con poca experiencia digital.

## Tecnologías

- Python 3.13 y Django 5.2 LTS
- PostgreSQL 16
- Bootstrap 5.3.8, servido en local
- django-axes para el bloqueo de accesos
- Docker y Docker Compose
- GitHub Actions para las pruebas y la cobertura
- ruff y SonarQube Cloud para la calidad del código

## Instalación

Solo se necesitan [Git](https://git-scm.com/) y [Docker](https://www.docker.com/products/docker-desktop/).

```bash
git clone https://github.com/javieresteban27/AgroGMAO.git
cd AgroGMAO
docker compose up --build
```

Abre <http://localhost:8000> y entra con `gerente1` y la contraseña `agrogmao-demo`. Son datos ficticios (ver [Datos de ejemplo](docs/datos-ejemplo.md)).

Para una instalación vacía, pon `DJANGO_DATOS_EJEMPLO=false` en `.env` antes del primer arranque y crea el primer usuario:

```bash
docker compose run --rm web python manage.py createsuperuser
```

Para parar la aplicación: `docker compose down`. Los datos se conservan.

> Esta configuración es para desarrollo. No la publiques en Internet tal como está.

## Configuración

Sin archivo `.env` se usan valores de desarrollo. Para cambiarlos, copia `.env.example` a `.env`.

| Variable | Para qué sirve |
| --- | --- |
| `DJANGO_SECRET_KEY` | Clave secreta de Django |
| `DJANGO_DEBUG` | Modo de depuración (`true` solo en desarrollo) |
| `DJANGO_ALLOWED_HOSTS` | Dominios permitidos, separados por comas |
| `DJANGO_COOKIES_SEGURAS` | `true` cuando se sirva por HTTPS |
| `DJANGO_SESSION_MINUTOS` | Minutos de inactividad hasta cerrar la sesión (120) |
| `DJANGO_DATOS_EJEMPLO` | `true` carga datos ficticios si no hay usuarios |
| `DJANGO_CLAVE_EJEMPLO` | Contraseña de los usuarios de ejemplo |
| `POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD` | Base de datos |

## Pruebas

```bash
docker compose run --rm web python manage.py test
```

La cobertura se calcula en la integración continua, con un mínimo del 80%.

## Estructura

| Carpeta | Contenido |
| --- | --- |
| `config/` | Configuración de Django |
| `core/` | Página de inicio y elementos comunes |
| `cuentas/` | Usuarios, acceso y permisos |
| `explotacion/` | Datos de la explotación, parámetros y clases de actividad |
| `equipos/` | Familias de equipos y equipos |
| `templates/` | Plantillas comunes |
| `docs/` | Documentación y cierres de sprint |

## Documentación

- [Modelo de datos](docs/modelo-datos.md)
- [Autenticación y sesión](docs/autenticacion.md)
- [Roles y permisos](docs/roles-y-permisos.md)
- [Gestión de usuarios](docs/gestion-de-usuarios.md)
- [Contraseñas](docs/contrasenas.md)
- [Familias de equipos](docs/familias-de-equipos.md)
- [Equipos](docs/equipos.md)
- [Calidad y análisis de código](docs/calidad.md)
- [Datos de la explotación](docs/datos-explotacion.md)
- [Clases de actividad y tarifas](docs/clases-de-actividad.md)
- [Datos de ejemplo](docs/datos-ejemplo.md)

## Calidad del código 

El análisis se ejecuta en cada pull request. [Ver el panel de SonarQube Cloud](https://sonarcloud.io/project/overview?id=javieresteban27_AgroGMAO)

## Gestión del proyecto

- **Código:** este repositorio de GitHub.
- **Tareas y planificación:** [Zube](https://zube.io/agrogmao/agrogmao/w/workspace-1/kanban)

## Cómo contribuir

El flujo de trabajo es el siguiente:

1. Cada cambio parte de un issue.
2. Se crea una rama corta desde `main` con el formato `tipo/número-descripcion` (por ejemplo, `feature/12-hoja-de-ruta`).
3. Se abre un pull request hacia `main` que cierre el issue (`Closes #12`).
4. Tras fusionarlo, se borra la rama.

## Licencia

Distribuido bajo la licencia MIT. Consulta el archivo [LICENSE](LICENSE) para más información.
