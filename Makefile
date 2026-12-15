SHELL := /bin/bash
COMPOSE ?= docker compose
SYSTEMCTL ?= systemctl --user
TUNNEL_SERVICE ?= cloudflared-app-regalos.service

.PHONY: install format lint format-check typecheck test coverage check migrate run stop logs status

install:
	uv sync

format:
	uv run ruff check --fix .
	uv run ruff format .

lint:
	uv run ruff check .

format-check:
	uv run ruff check .
	uv run ruff format --check .

typecheck:
	uv run basedpyright

test:
	uv run pytest

coverage:
	uv run pytest --cov=src --cov-report=term-missing

check: format-check typecheck coverage
	uv run pre-commit run --all-files

migrate:
	$(COMPOSE) run --rm --no-deps app alembic upgrade head

run:
	$(COMPOSE) build app
	$(MAKE) migrate
	$(COMPOSE) up -d --wait
	$(SYSTEMCTL) enable --now $(TUNNEL_SERVICE)

stop:
	-$(SYSTEMCTL) disable --now $(TUNNEL_SERVICE)
	-$(COMPOSE) down

logs:
	$(COMPOSE) logs -f app

status:
	$(COMPOSE) ps
	$(SYSTEMCTL) status $(TUNNEL_SERVICE) --no-pager
