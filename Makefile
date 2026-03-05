.PHONY: ensure-poetry init mysql-create mysql-down mysql-reset seed-data db-up db-down db-reset poetry-install migrate revision run backend-install backend-migrate backend-revision backend-run clean

DOCKER_COMPOSE_FILE := docker/docker-compose.yml
MYSQL_SERVICE := db
MYSQL_ROOT_PASSWORD ?= root
MYSQL_DATABASE ?= academic_manager
MYSQL_USER ?= academic
MYSQL_PASSWORD ?= academic
SEED_FILE ?= seed/initial_data.json
REVISION_MSG ?= new revision
POETRY := $(shell command -v poetry 2>/dev/null || printf '%s' "$(HOME)/.local/bin/poetry")

ensure-poetry:
	@if [ -x "$(POETRY)" ]; then \
		echo "Using Poetry: $(POETRY)"; \
	else \
		echo "Poetry not found. Installing with pip --user..."; \
		python3 -m pip install --user poetry || python3 -m pip install --user --break-system-packages poetry; \
		echo "Using Poetry: $(POETRY)"; \
	fi

init: ensure-poetry
	$(POETRY) config virtualenvs.in-project true --local
	$(POETRY) env use python3
	$(POETRY) install --with dev

# Main targets requested
mysql-create:
	docker compose -f $(DOCKER_COMPOSE_FILE) up -d $(MYSQL_SERVICE)
	@echo "Waiting for MySQL to be ready..."
	@until docker compose -f $(DOCKER_COMPOSE_FILE) exec -T $(MYSQL_SERVICE) mysqladmin ping -h 127.0.0.1 -uroot -p$(MYSQL_ROOT_PASSWORD) --silent; do \
		sleep 2; \
	done
	docker compose -f $(DOCKER_COMPOSE_FILE) exec -T $(MYSQL_SERVICE) mysql -uroot -p$(MYSQL_ROOT_PASSWORD) -e "CREATE DATABASE IF NOT EXISTS $(MYSQL_DATABASE); CREATE USER IF NOT EXISTS '$(MYSQL_USER)'@'%' IDENTIFIED WITH mysql_native_password BY '$(MYSQL_PASSWORD)'; ALTER USER '$(MYSQL_USER)'@'%' IDENTIFIED WITH mysql_native_password BY '$(MYSQL_PASSWORD)'; GRANT ALL PRIVILEGES ON $(MYSQL_DATABASE).* TO '$(MYSQL_USER)'@'%'; FLUSH PRIVILEGES;"
	@echo "MySQL is ready. App DB user: $(MYSQL_USER)"
	$(MAKE) seed-data

seed-data: migrate
	$(POETRY) run python -m app.seed_data --file $(SEED_FILE)

run: migrate
	$(POETRY) run uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload

# Supporting targets
mysql-down:
	docker compose -f $(DOCKER_COMPOSE_FILE) down

mysql-reset:
	docker compose -f $(DOCKER_COMPOSE_FILE) down -v
	$(MAKE) mysql-create

poetry-install: ensure-poetry
	$(POETRY) install

migrate: ensure-poetry
	$(POETRY) run alembic upgrade head

revision: ensure-poetry
	$(POETRY) run alembic revision --autogenerate -m "$(REVISION_MSG)"

# Backward-compatible aliases
backend-install: poetry-install
backend-migrate: migrate
backend-revision: revision
backend-run: run

db-up: mysql-create

db-down: mysql-down

db-reset: mysql-reset

clean:
	find . -type d -name "__pycache__" -prune -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete
	find . -type f -name "*.pyo" -delete
	rm -rf .pytest_cache .mypy_cache .ruff_cache .coverage htmlcov dist build
	@echo "API clean complete."
