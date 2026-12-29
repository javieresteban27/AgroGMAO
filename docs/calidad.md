# Calidad y análisis de código (DE-06)

## Herramientas

| Herramienta | Para qué | Dónde se ejecuta |
| --- | --- | --- |
| ruff | Estilo (PEP8), orden de imports y errores habituales, y formato | En local y en la integración continua |
| coverage | Cobertura de las pruebas | En la integración continua |
| SonarQube Cloud | Métricas de tamaño, complejidad, duplicación, seguridad y cobertura | En la integración continua |

## Decisiones

- **Longitud de línea de 88 caracteres.** PEP 8 recomienda 79, pero admite más si el equipo lo acuerda. Se usa 88, el valor por defecto de ruff.
- **Reglas de ruff elegidas a mano** (E, W, F, I, N, B), para que no cambien si ruff cambia sus valores por defecto.
- **Migraciones excluidas** del linter y del análisis de Sonar, porque las genera Django.
- **Boostrap excluido** del análisis de Sonar (`core/static/`), porque es código de terceros minificado.
- **Acciones de GitHub fijadas al hash del commit**, por una recomendación de Sonar que evita que una etiqueta pueda cambiar sin aviso.

## Condiciones de uso de la herramienta

SonarQube Cloud se usa con el plan gratuito, que permite analizar repositorios públicos. El repositorio es público y usa la licencia MIT.
Plan asignado: Base plan. Condiciones revisadas el 12 de diciembre de 2026.

## Cómo ejecutarlo en local

    docker compose run --rm web sh -c "pip install -q --require-hashes --only-binary :all: -r requirements-dev.txt && ruff check . && ruff format --check ."

El análisis de Sonar solo se ejecuta en GitHub Actions y necesita el secreto `SONAR_TOKEN`.

## Primer informe

Referencia inicial (12 de diciembre de 2026): análisis del pull request #58 (rama `chore/6-calidad-codigo` hacia `main`, commit `b1dbd71`). Las cifras corresponden al proyecto completo en esa rama; el pull request añade 114 líneas nuevas.

| Métrica | Valor |
| --- | --- |
| Puerta de calidad (Sonar way) | Superada |
| Seguridad, fiabilidad y mantenibilidad (código nuevo del PR) | 0 incidencias, nota A en las tres |
| Cobertura | 95,7% (467 líneas por cubrir) |
| Duplicaciones | 0,0% (1,1 mil líneas) |
| Puntos críticos de seguridad | 0 |

![Informe inicial de Sonar](img/sonar-informe-inicial.png)

El análisis de `main` marcó siete incidencias de seguridad que ya existían antes de este análisis. Tres se corrigieron (método HTTP de la pantalla de inicio e instalación solo de paquetes binarios en Docker y en la integración continua) y cuatro se aceptaron en Sonar con su justificación: `COPY . .` (el `.dockerignore` excluye `.env`), el bloqueo de dependencias con hashes (resuelto después en la tarjeta #61) y la ejecución como `root` (se endurecerá en DE-07). También se corrigió una incidencia de accesibilidad del formulario de acceso (`autofocus`).

## Dependencias

Las dependencias directas se declaran en `requirements.in` y `requirements-dev.in`. Los archivos `requirements.txt` y `requirements-dev.txt` se generan con pip-tools, incluyen las transitivas con sus hashes y **no se editan a mano**.

Para añadir, quitar o cambiar la versión de una dependencia, edita el `.in` y regenera los dos archivos:

```powershell
docker run --rm -v "${PWD}:/app" -w /app python:3.13-slim sh -c "pip install -q pip-tools==7.7.0 && pip-compile -q --generate-hashes --strip-extras -o requirements.txt requirements.in && pip-compile -q --generate-hashes --strip-extras -o requirements-dev.txt requirements-dev.in"
```

Para actualizar solo una dependencia transtiva, añade `--upgrade-package <nombre>` a los dos `pip-compile`.

Se genera dentro de un contenedor Linux porque en Windows el resultado incluye paquetes distintos. Después reconstruye la imagen (`docker compose build web`) y ejecuta las pruebas.