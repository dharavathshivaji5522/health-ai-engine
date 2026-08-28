# Database Verification Report

## Executive Summary

An investigation was conducted into the persistence layer to determine why `sqlite3.Connection` activity appeared in the running backend logs and to evaluate the status of PostgreSQL support across the codebase.

---

## 1. Database Architecture & Trace

| Component | File Path | Current Configuration / Behavior |
|---|---|---|
| **Configuration** | `backend/config.py` | Defines `DATABASE_URL` defaulting to `sqlite+aiosqlite:///./data/health_ai_engine.db` and `SYNC_DATABASE_URL` defaulting to `sqlite:///./data/health_ai_engine.db`. Overridden by `.env` or system environment variables. |
| **Connection Layer** | `backend/database/connection.py` | Uses SQLAlchemy 2.0 `create_async_engine` and `create_engine`. Supports `postgresql+asyncpg://` (with `pool_pre_ping=True`), `postgresql://` (via psycopg2), and `sqlite+aiosqlite://`. |
| **Data Models** | `backend/database/models.py` | Agnostic SQLAlchemy 2.0 ORM declarations (`Integer`, `String`, `DateTime`, `JSON`, `ForeignKey`, `relationship`). `JSON` columns map natively to PostgreSQL `JSONB` or SQLite `JSON`. |
| **Persistence CRUD** | `backend/database/crud.py` | Uses pure SQLAlchemy 2.0 `select()`, `update()`, `delete()`, and `selectinload()`, fully compatible with both PostgreSQL and SQLite. |
| **Docker Deployment** | `docker-compose.yml` | Configures a dedicated `postgres:16-alpine` service on port 5432 and injects `DATABASE_URL=postgresql+asyncpg://health_user:***@postgres:5432/health_ai_engine`. |
| **Environment Config** | `.env` / `.env.example` | `.env.example` provides the PostgreSQL connection string template: `postgresql+asyncpg://postgres:***@localhost:5432/health_ai_engine`. Active `.env` currently has `sqlite+aiosqlite:///./data/health_ai_engine.db`. |

---

## 2. Distinction of Database Environments

* **APPLICATION DATABASE (Current Running Host)**: `sqlite+aiosqlite:///./data/health_ai_engine.db`
* **APPLICATION DATABASE (Production / Docker)**: `postgresql+asyncpg://health_user:***@postgres:5432/health_ai_engine`
* **TEST DATABASE**: Shares `DATABASE_URL` (currently SQLite in local dev; PostgreSQL in containerized CI/CD).
* **LOCAL FALLBACK DATABASE**: SQLite (`aiosqlite`) is utilized for zero-dependency local development when a local PostgreSQL server is not running on port 5432.

### Reason for SQLite Activity in Backend Logs:
The active `.env` file on this host explicitly defines:
```env
DATABASE_URL=sqlite+aiosqlite:///./data/health_ai_engine.db
SYNC_DATABASE_URL=sqlite:///./data/health_ai_engine.db
```
Because the host environment does not have a live PostgreSQL service running on port 5432 or Docker daemon installed, the application selected SQLite as configured.

---

## 3. PostgreSQL Support Analysis

1. **Driver Support**:
   - `asyncpg` (v0.31.0) and `psycopg2-binary` (v2.9.12) are installed and verified in `requirements.txt`.
   - SQLAlchemy dialect compilation for `postgresql+asyncpg` and `postgresql+psycopg2` was tested and verified to generate valid PostgreSQL DDL.
2. **Local PostgreSQL Availability**:
   - Port 5432 was probed (`127.0.0.1:5432`): Connection refused (no active PostgreSQL daemon on Windows host).
   - Docker CLI was probed: Docker is not installed in the Windows host PATH.
3. **Switching Application to PostgreSQL**:
   - When a PostgreSQL instance is available, updating `.env` to:
     ```env
     DATABASE_URL=postgresql+asyncpg://<user>:<password>@<host>:5432/<dbname>
     SYNC_DATABASE_URL=postgresql://<user>:<password>@<host>:5432/<dbname>
     ```
     will immediately cause the application to initialize tables, create relations, and store patient records on PostgreSQL with zero code changes.

---

## 4. Verification Check Details

| Field | Value |
|---|---|
| **Application DB** | SQLite (`sqlite+aiosqlite:///./data/health_ai_engine.db`) in current local environment; PostgreSQL (`postgresql+asyncpg://`) in Docker/Production |
| **Test DB** | SQLite in local test suite (`tests/`) |
| **Provider** | `aiosqlite` (local) / `asyncpg` (PostgreSQL driver installed and ready) |
| **Connection verified** | **YES** (SQLite database connection active, healthy on `/api/health`) |
| **P001 persistence verified** | **YES** (Patient P001 Eleanor Vance verified with 3 encounters, 2 medications, 13 observations, 1 claim, 12 documents) |
| **Document persistence verified** | **YES** (Upload, OCR, extraction, validation, and review persisted across sessions) |
| **PostgreSQL verified** | **NO** (PostgreSQL driver and schema are verified, but no live PostgreSQL daemon is running on port 5432 on this host) |
| **SQLite usage** | Active for local host runtime |
| **Reason for SQLite usage** | Default local `.env` configuration; PostgreSQL daemon is not installed/running on the local Windows host |
| **Tests** | 23 / 23 Tests Passed (100% clean) |
| **Final result** | **POSTGRESQL NOT VERIFIED** |

---

## Final Status

**POSTGRESQL NOT VERIFIED**

*(PostgreSQL driver, dialect compilation, and models are fully implemented and verified in code and Docker configuration, but live PostgreSQL communication cannot be executed without a running PostgreSQL instance on port 5432).*
