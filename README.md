# g3-stats-progress

Microservicio para consultar estadísticas de lectura y gestionar el progreso de lectura de los usuarios de bUkS.

Construido con Django, Django REST Framework y MongoDB. La API expone una vista de salud, estadísticas por periodo y operaciones de progreso sobre datos de demostración.

## Funcionalidades

- Consulta del progreso de lectura de los usuarios.
- Consulta y actualización de una entrada de progreso.
- Creación simulada de una entrada de progreso.
- Estadísticas generales, mensuales y anuales.
- Comprobación de estado del servicio.
- Documentación OpenAPI mediante Swagger.

## Estado actual

La API está preparada para integrar MongoDB, pero las vistas de estadísticas y progreso usan actualmente archivos JSON de `src/common/data/` como datos de demostración.

Por este motivo, `POST`, `PATCH` y `DELETE` devuelven respuestas simuladas y no modifican una base de datos persistente. La lógica de persistencia está pendiente de implementación.

## Requisitos

- Python 3.13 o superior.
- [uv](https://docs.astral.sh/uv/) para la ejecución local recomendada.
- Docker y Docker Compose para ejecutar MongoDB y la aplicación en contenedores.

## Configuración

El proyecto lee su configuración desde un archivo `.env`.

```dotenv
DB_NAME=buks_stats-progress
DB_ROOT_USERNAME=stats-progress
DB_ROOT_PASSWORD=stats-progress
DB_HOST=db
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1
```

Para Docker Compose, conserva `DB_HOST=db`. Para ejecutar Django directamente en el host mientras MongoDB se ejecuta en Docker, usa `DB_HOST=localhost`.

Puede copiarse el archivo de ejemplo como punto de partida:

```bash
cp .env.example .env
```

## Ejecución con Docker

Desde la raíz del proyecto:

```bash
docker compose up --build
```

La aplicación estará disponible en `http://localhost:8000`. La API base es:

```text
http://localhost:8000/api/v1/stats-progress/
```

Detener los servicios:

```bash
docker compose down
```

Para conservar los datos de MongoDB al detener los servicios, no uses `-v` con el comando anterior.

## Ejecución local

1. Crear el archivo `.env` y configurar `DB_HOST=localhost`.
2. Iniciar únicamente MongoDB:

   ```bash
   docker compose up db -d
   ```

3. Instalar las dependencias y arrancar el servidor.

   Con [uv](https://docs.astral.sh/uv/):

   ```bash
   uv sync
   uv run python manage.py migrate
   uv run python manage.py runserver
   ```

   Con `venv` y `pip`:

   ```bash
   python3.13 -m venv .venv
   source .venv/bin/activate
   python -m pip install --upgrade pip
   python -m pip install .
   python manage.py migrate
   python manage.py runserver
   ```

## API

Todos los endpoints se encuentran bajo `/api/v1/stats-progress/`.

| Método   | Ruta                       | Descripción                                         |
| -------- | -------------------------- | --------------------------------------------------- |
| `GET`    | `health/`                  | Comprueba el estado del servicio.                   |
| `GET`    | `progress/`                | Lista los progresos de lectura disponibles.         |
| `POST`   | `progress/`                | Devuelve una entrada de progreso simulada.          |
| `GET`    | `progress/<progress_id>`   | Devuelve el progreso de demostración.               |
| `PATCH`  | `progress/<progress_id>`   | Devuelve el progreso con `currentPage` actualizado. |
| `DELETE` | `progress/<progress_id>`   | Devuelve una respuesta vacía con estado `204`.      |
| `GET`    | `statistics/`              | Devuelve estadísticas generales.                    |
| `GET`    | `statistics/?period=month` | Devuelve estadísticas mensuales.                    |
| `GET`    | `statistics/?period=year`  | Devuelve estadísticas anuales.                      |

El valor predeterminado de `period` es `general`.

Todas las rutas, salvo `health/` y la documentación, piden `Authorization: Bearer <token>` con el JWT de Auth.
Con `ENV=local` también vale `Bearer dummy-<userId>`. Sin un token válido responden 401.

Ejemplos:

```bash
curl http://localhost:8000/api/v1/stats-progress/health/
curl -H "Authorization: Bearer dummy-ana" "http://localhost:8000/api/v1/stats-progress/statistics/?period=year"
curl -H "Authorization: Bearer dummy-ana" http://localhost:8000/api/v1/stats-progress/progress/
```

## Documentación de OpenAPI

- Swagger UI: `http://localhost:8000/api/v1/stats-progress/docs/`
- Esquema OpenAPI: `http://localhost:8000/api/v1/stats-progress/schema`
- OpenAPI JSON: `http://localhost:8000/api/v1/stats-progress/openapi.json/`

## Pruebas

Ejecutar la suite de pruebas con Django:

```bash
uv run python manage.py test
```
