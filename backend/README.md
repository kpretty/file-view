# File View Backend

Backend service for file viewing and analysis system with DuckDB.

## Features

- Support multiple file formats: CSV, Excel, JSON, Parquet, Avro
- Load data from URLs
- DuckDB-based data processing
- RESTful API endpoints

## Quick Start

```bash
# Install dependencies
uv sync

# Run the server
uv run uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

## API Endpoints

- `POST /api/upload` - Upload file
- `POST /api/load-url` - Load data from URL
- `GET /api/tables` - Get all tables
- `GET /api/tables/{table_name}/data` - Get table data
- `GET /api/tables/{table_name}/stats` - Get table statistics
- `POST /api/tables/query` - Query table data
- `DELETE /api/tables/{table_name}` - Delete table
- `GET /api/health` - Health check