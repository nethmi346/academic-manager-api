# Academic Manager API

FastAPI backend for Academic Manager.

Base URL: `http://localhost:8000/api/v1/`
Swagger: `http://localhost:8000/docs`

## Prerequisites

- Docker + Docker Compose plugin
- Python 3.11+ (3.12 works)
- `make`
- `poetry` (optional, because `make init` can install it)

## Install Prerequisites (Ubuntu/Debian)

```bash
sudo apt update
sudo apt install -y make docker.io docker-compose-plugin python3 python3-pip python3-venv

# Optional: run docker without sudo (requires new shell/login)
sudo usermod -aG docker $USER

# Optional: install poetry globally for your user
python3 -m pip install --user poetry

echo 'export PATH="$HOME/.local/bin:$PATH"' >> ~/.bashrc
source ~/.bashrc
```

Verify:

```bash
docker --version
docker compose version
python3 --version
make --version
poetry --version
```

## Quick Start

```bash
cd /home/nethmi/Code/nethmi346/academic-manager-api
make init
make mysql-create
make run
```

What this does:

- `make init`: creates local `.venv` and installs dev dependencies
- `make mysql-create`: starts MySQL, creates DB/user, runs migrations, seeds initial data
- `make run`: ensures migrations are applied, then starts FastAPI

## Database and Seed Data

Seed file: `seed/initial_data.json`

Seed script: `app/seed_data.py`

Seeding is idempotent (safe to run repeatedly).

```bash
make seed-data
```

You can provide another seed file:

```bash
make seed-data SEED_FILE=seed/my_data.json
```

## Make Targets

- `make init` - bootstrap local poetry environment
- `make mysql-create` - start MySQL + create app DB/user + migrate + seed
- `make seed-data` - load seed data into DB
- `make migrate` - run Alembic migrations
- `make revision REVISION_MSG="message"` - create Alembic revision
- `make run` - run FastAPI (`uvicorn app.main:app --reload`)
- `make mysql-down` - stop DB container
- `make mysql-reset` - recreate DB volume, then run `mysql-create`

Compatibility aliases still work: `db-up`, `db-down`, `db-reset`, `backend-install`, `backend-migrate`, `backend-revision`, `backend-run`.

## Environment Variables

Defaults come from `.env`:

- `MYSQL_USER=academic`
- `MYSQL_PASSWORD=academic`
- `MYSQL_HOST=127.0.0.1`
- `MYSQL_PORT=3306`
- `MYSQL_DATABASE=academic_manager`

## Docs

- API contract: `docs/API_CONTRACT.md`
- Architecture: `docs/ARCHITECTURE.md`
- Database schema: `docs/DATABASE_SCHEMA.md`
