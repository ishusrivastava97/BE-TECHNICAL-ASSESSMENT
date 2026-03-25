# Backend Developer Technical Assessment

## Overview
A Dockerized data pipeline with 3 services:
1. **Flask API** (`mock-server`) — Mock customer data server (port 5000)
2. **FastAPI** (`pipeline-service`) — Data ingestion pipeline with auto-pagination and upsert using DLT (port 8000)
3. **PostgreSQL** — Persistent data storage (port 5432)

## Tech Stack
- **Python 3.10**
- **Flask 3.0** — Mock API server
- **FastAPI + Uvicorn** — Ingestion & query service
- **PostgreSQL 15** — Database
- **SQLAlchemy 2.0** — ORM
- **dlt (Data Load Tool)** — Pagination & upsert pipeline
- **Docker & Docker Compose** — Container orchestration

## Getting Started

1. Start all services (first run will build images):
```bash
docker-compose up -d --build
```

2. Verify all containers are running:
```bash
docker-compose ps
```

## Endpoints

### Flask Mock Server (`localhost:5000`)

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/health` | Health check — `{"status": "ok"}` |
| GET | `/api/customers?page=1&limit=10` | Paginated customer list |
| GET | `/api/customers/{id}` | Single customer by ID |

### FastAPI Pipeline Service (`localhost:8000`)

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/health` | Health check — `{"status": "ok"}` |
| POST | `/api/ingest` | Ingest all customers from Flask into PostgreSQL |
| GET | `/api/customers?page=1&limit=10` | Paginated customers from DB |
| GET | `/api/customers/{id}` | Single customer from DB |

## Sample curl Commands

```bash
# 1. Test Flask Mock Server
curl "http://localhost:5000/api/customers?page=1&limit=5"

# 2. Trigger data ingestion into Postgres
curl -X POST http://localhost:8000/api/ingest

# 3. Retrieve paginated records from the database
curl "http://localhost:8000/api/customers?page=1&limit=5"

# 4. Get single customer (replace with actual customer_id)
curl http://localhost:8000/api/customers/<customer_id>
```

## Project Structure
```
project-root/
├── docker-compose.yml
├── README.md
├── mock-server/
│   ├── Dockerfile
│   ├── requirements.txt
│   ├── app.py
│   ├── generate_data.py
│   └── data/
│       └── customers.json
└── pipeline-service/
    ├── Dockerfile
    ├── requirements.txt
    ├── database.py
    ├── main.py
    ├── models/
    │   └── customer.py
    └── services/
        └── ingestion.py
```
