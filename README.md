# Currency Converter & Auditing Engine

A dual-interface foreign exchange platform engineered with Python, featuring a standalone **Command-Line Interface (CLI)** with `pytest` verification and a production-ready **FastAPI REST microservice** with database-backed caching and transaction audit logs.

---

## Evolution: From Core CLI to Enterprise Backend

This project tracks an architectural progression from a local terminal-based financial script into a scalable backend microservice:

### 1. Version 1.0: Python Core CLI (`currency_converter.py`)
* **CS50P Foundation:** Built as a Python command-line utility utilizing `argparse` for parsing currency parameters (`-a/--amount`, `-f/--fro`, `-t/--to`).
* **Precision Arithmetic:** Implemented `decimal.Decimal` to eliminate binary floating-point rounding errors in currency transactions.
* **Resilient File Caching:** Integrated flat-file JSON caching (`rates.json`) to minimize redundant network requests and fall back gracefully during API limits.
* **Automated Unit Testing:** Fully verified with an automated `pytest` suite in `test_currency_converter.py` to assert conversion math and error handling.

### 2. Version 2.0: RESTful Microservice (`FastAPI + SQLAlchemy`)
* **Relational Database Caching:** Upgraded from flat JSON files to a relational `cached_rates` table with automated 1-hour time-to-live (TTL) expiration.
* **Immutable Audit Trail:** Added persistent `conversion_audits` logging to track every conversion, rate applied, converted amount, and UTC timestamp.
* **REST API & Schema Validation:** Transitioned to **FastAPI** with **Pydantic** models to strictly validate ISO currency codes and prevent negative or malformed inputs.
* **Interactive API Docs:** Auto-generated Swagger UI (`/docs`) and ReDoc (`/redoc`) for live endpoint testing.

---

## Architecture

```mermaid
flowchart TD
    subgraph Clients ["Client Interfaces"]
        CLI["v1.0 CLI Entrypoint<br/>(currency_converter.py)"]
        HTTP["v2.0 REST API Client<br/>(HTTP POST /api/v1/convert)"]
    end

    subgraph Core ["Backend Engine"]
        Router["FastAPI Router<br/>(Pydantic Validation)"]
        Service["Service Layer<br/>(Decimal Arithmetic Engine)"]
    end

    subgraph Data ["Data & External Services"]
        CacheDB[("Rate Cache<br/>(cached_rates table)")]
        AuditDB[("Audit Trail<br/>(conversion_audits table)")]
        ExternalAPI["External FX Provider<br/>(Exchange Rate API)"]
    end

    CLI --> Service
    HTTP --> Router
    Router --> Service

    Service -->|1. Check Cache| CacheDB
    CacheDB -->|Hit < 1hr| Service
    CacheDB -->|Miss / Stale| ExternalAPI
    ExternalAPI -->|Update Cache| CacheDB
    ExternalAPI -->|Fresh Rate| Service

    Service -->|2. Log Record| AuditDB
```


## Tech Stack

* **Language:** Python 3.10+
* **Web Framework:** FastAPI, Uvicorn
* **Database & ORM:** SQLAlchemy, SQLite (PostgreSQL-ready)
* **Data Validation:** Pydantic v2
* **Testing & Tools:** Pytest, Requests, Python-dotenv, Argparse

---

## Project Structure

```text
.
├── currency_converter.py       # v1.0 CLI engine
├── test_currency_converter.py  # v1.0 Pytest unit test suite
├── main.py                     # v2.0 FastAPI application router
├── models.py                   # v2.0 SQLAlchemy ORM database models
├── schemas.py                  # v2.0 Pydantic request/response schemas
├── services.py                 # v2.0 Exchange rate caching & conversion engine
├── database.py                 # v2.0 Database connection & session factory
├── requirements.txt            # Project dependencies
├── .env                        # Environment configurations
└── README.md                   # Project documentation
```

## Getting Started

### 1. Clone & Set Up Environment
```bash
git clone https://github.com/eddiembui/currency_conv_backend.git
cd currency_conv_backend

python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Configure Environment Variables

Create a `.env` file in the root directory:

```env
API_URL=https://open.er-api.com/v6/latest/ # Or your own API
```

## Running the Applications

### 1. Version 1.0 CLI & Automated Tests

Run direct terminal conversions:
```bash
python currency_converter.py -a 100 -f USD -t KES
```

Execute the unit test suite:
```bash
pytest test_currency_converter.py
```

### 2. Version 2.0 REST API Service

Start the local server using Uvicorn:
```bash
uvicorn main:app --reload

Response:
Base URL: http://127.0.0.1:8000
Interactive Swagger UI: http://127.0.0.1:8000/docs
ReDoc: http://127.0.0.1:8000/redoc
```


## API Reference

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `GET` | `/health` | Server health check endpoint |
| `POST` | `/api/v1/convert` | Execute currency conversion & log audit trail |
| `GET` | `/api/v1/history` | Retrieve recent conversion transaction history |


### Example Conversion Request (`POST /api/v1/convert`)

```json
{
  "fro": "USD",
  "to": "KES",
  "amount": 250.00
}
```

### Example Response

```json
{
  "base_code": "USD",
  "target_code": "KES",
  "original_amount": "250.00",
  "converted_amount": "32250.00",
  "conversion_rate": "129.00",
  "rate_source": "LIVE_API",
  "created_at": "2026-08-29T23:10:00Z"
}
```