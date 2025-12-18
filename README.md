# Phone Validator

Sistema para validar números telefónicos de varios países de Latinoamérica (GT, SV, HN, PA, DO, MX, CO, EC).

## Introducción

Este proyecto proporciona:

- Validadores por país (móvil, fijo, inválido).
- Pipeline ETL para cargar archivos Excel/CSV y procesarlos.
- API REST con FastAPI para validar individualmente o por lotes.
- Persistencia en PostgreSQL.

## Arquitectura

- `api/` - Endpoints, controladores y esquemas Pydantic.
- `etl/` - Extractor, Transformer, Loader y Pipeline.
- `validators/` - Validadores por país y selector.
- `db/` - Conexión, modelo ORM, CRUD y `schema.sql`.
- `models/` - Pydantic y reglas por país.
- `utils/` - Logger y utilidades de archivos.
- `data/` - `input/` y `output/` para muestras.

## Requisitos

- Python 3.12+
- PostgreSQL

## Instalación (local)

1. Clonar el repo.
2. Crear y activar un entorno virtual:

```powershell
python -m venv .venv; .\.venv\Scripts\Activate.ps1
```

3. Instalar dependencias:

```powershell
pip install -r requirements.txt
```

o con `pyproject.toml`:

```powershell
pip install .
```

4. Configurar `.env` (copiar `.env.example` y modificar).

5. Crear la base de datos y ejecutar `db/schema.sql`.

## Cómo correr el ETL desde CLI

```powershell
python main.py --file data/input/example_gt.csv --country GT --export data/output/result_gt.csv --save-db
```

El ETL soporta tanto archivos Excel (`.xlsx`) como CSV (`.csv`).

## Cómo correr la API

Windows PowerShell:

```powershell
uvicorn api:app --reload --host 0.0.0.0 --port 8000
```

Linux/macOS:

```bash
./run_api.sh
```

### Endpoints

- `POST /validate` - Valida un número individual.
- `POST /validate/bulk` - Sube un Excel/CSV y ejecuta ETL.
- `GET /records` - Lista registros con filtros.
- `GET /records/{id}` - Obtiene un registro por id.

## Ejemplos de request

Validación individual:

```json
POST /validate
{
  "number": "55123456",
  "country": "GT"
}
```

Bulk upload (curl):

```bash
curl -F "file=@data/input/example_gt.csv" -F "country=GT" http://localhost:8000/validate/bulk
```

## Roadmap

- Añadir más países.
- Mecanismo de colas para cargas masivas.
- Dashboard de métricas.
