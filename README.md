# Customer Data Pipeline

A data pipeline that fetches customer data from a Flask mock server and ingests it into PostgreSQL through a FastAPI service.

## Architecture

```
Flask (JSON) → FastAPI (Ingest) → PostgreSQL → API Response
```

- **Flask Mock Server** (port 5000): Serves customer data from a JSON file
- **FastAPI Pipeline** (port 8000): Fetches data from Flask, stores in PostgreSQL
- **PostgreSQL**: Stores customer records

## Prerequisites

- Docker Desktop (running)
- Python 3.10+
- Git

## Getting Started

```bash
# start all services
docker-compose up -d

# check if everything is running
docker-compose ps
```

## API Endpoints

### Flask Mock Server (port 5000)

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/customers` | GET | Paginated customer list |
| `/api/customers/{id}` | GET | Single customer by ID |
| `/api/health` | GET | Health check |

### FastAPI Pipeline (port 8000)

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/ingest` | POST | Ingest data from Flask into DB |
| `/api/customers` | GET | Get customers from DB |
| `/api/customers/{id}` | GET | Get single customer from DB |

## Testing

```bash
# test flask mock server
curl http://localhost:5000/api/customers?page=1&limit=5
curl http://localhost:5000/api/customers/CUST001
curl http://localhost:5000/api/health

# trigger data ingestion
curl -X POST http://localhost:8000/api/ingest

# get customers from database
curl http://localhost:8000/api/customers?page=1&limit=5
curl http://localhost:8000/api/customers/CUST001
```

## Project Structure

```
customer-data-pipeline/
├── docker-compose.yml
├── README.md
├── mock-server/
│   ├── app.py
│   ├── data/customers.json
│   ├── Dockerfile
│   └── requirements.txt
└── pipeline-service/
    ├── main.py
    ├── models/customer.py
    ├── services/ingestion.py
    ├── database.py
    ├── Dockerfile
    └── requirements.txt
```

## Stopping Services

```bash
docker-compose down
```
