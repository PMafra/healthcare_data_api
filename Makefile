.PHONY: help setup up down restart logs shell db-shell test clean build migrate seed format lint check install dev-install

# Default target - show help
.DEFAULT_GOAL := help

# Colors for output
BLUE := \033[0;34m
GREEN := \033[0;32m
YELLOW := \033[0;33m
RED := \033[0;31m
NC := \033[0m # No Color

##@ General

help: ## Display this help message
	@echo "$(BLUE)Healthcare Data Processing API - Development Commands$(NC)"
	@echo ""
	@awk 'BEGIN {FS = ":.*##"; printf "Usage:\n  make $(GREEN)<target>$(NC)\n"} /^[a-zA-Z_0-9-]+:.*?##/ { printf "  $(GREEN)%-20s$(NC) %s\n", $$1, $$2 } /^##@/ { printf "\n$(YELLOW)%s$(NC)\n", substr($$0, 5) } ' $(MAKEFILE_LIST)

##@ Setup & Installation

setup: ## Initial setup - copy .env and create lockfile
	@echo "$(BLUE)Setting up project...$(NC)"
	@if [ ! -f .env ]; then \
		cp .env.example .env; \
		echo "$(GREEN)✓ Created .env file from .env.example$(NC)"; \
	else \
		echo "$(YELLOW)⚠ .env file already exists, skipping$(NC)"; \
	fi
	@if [ ! -f uv.lock ]; then \
		uv lock; \
		echo "$(GREEN)✓ Generated uv.lock$(NC)"; \
	else \
		echo "$(YELLOW)⚠ uv.lock already exists, skipping$(NC)"; \
	fi
	@echo "$(GREEN)✓ Setup complete! Run 'make up' to start the application$(NC)"

install: ## Install dependencies locally (creates virtual environment)
	@echo "$(BLUE)Installing dependencies...$(NC)"
	uv sync
	@echo "$(GREEN)✓ Dependencies installed$(NC)"

dev-install: ## Install dependencies including dev dependencies
	@echo "$(BLUE)Installing dependencies with dev tools...$(NC)"
	uv sync --dev
	@echo "$(GREEN)✓ Dev dependencies installed$(NC)"

##@ Docker Operations

up: ## Start all services (database + API)
	@echo "$(BLUE)Starting services...$(NC)"
	docker compose up

up-d: ## Start all services in detached mode
	@echo "$(BLUE)Starting services in background...$(NC)"
	docker compose up -d
	@echo "$(GREEN)✓ Services started$(NC)"
	@echo "$(YELLOW)API: http://localhost:8000$(NC)"
	@echo "$(YELLOW)Docs: http://localhost:8000/docs$(NC)"

down: ## Stop all services
	@echo "$(BLUE)Stopping services...$(NC)"
	docker compose down
	@echo "$(GREEN)✓ Services stopped$(NC)"

down-v: ## Stop all services and remove volumes (clean database)
	@echo "$(RED)Stopping services and removing volumes...$(NC)"
	docker compose down -v
	@echo "$(GREEN)✓ Services stopped and volumes removed$(NC)"

restart: ## Restart all services
	@echo "$(BLUE)Restarting services...$(NC)"
	docker compose restart
	@echo "$(GREEN)✓ Services restarted$(NC)"

build: ## Build Docker images
	@echo "$(BLUE)Building Docker images...$(NC)"
	docker compose build
	@echo "$(GREEN)✓ Images built$(NC)"

rebuild: ## Rebuild Docker images without cache
	@echo "$(BLUE)Rebuilding Docker images from scratch...$(NC)"
	docker compose build --no-cache
	@echo "$(GREEN)✓ Images rebuilt$(NC)"

##@ Logs & Monitoring

logs: ## Show logs from all services
	docker compose logs -f

logs-api: ## Show logs from API service only
	docker compose logs -f api

logs-db: ## Show logs from database service only
	docker compose logs -f db

status: ## Show status of all services
	@echo "$(BLUE)Service Status:$(NC)"
	@docker compose ps

health: ## Check API health endpoint
	@echo "$(BLUE)Checking API health...$(NC)"
	@curl -s http://localhost:8000/health | python3 -m json.tool 2>/dev/null || curl -s http://localhost:8000/health || echo "$(RED)✗ API is not responding$(NC)"

##@ Database Operations

migrate: ## Run database migrations
	@echo "$(BLUE)Running database migrations...$(NC)"
	docker compose exec api uv run alembic upgrade head
	@echo "$(GREEN)✓ Migrations complete$(NC)"

migrate-create: ## Create a new migration (usage: make migrate-create MSG="description")
	@if [ -z "$(MSG)" ]; then \
		echo "$(RED)Error: MSG is required. Usage: make migrate-create MSG='your message'$(NC)"; \
		exit 1; \
	fi
	@echo "$(BLUE)Creating migration: $(MSG)$(NC)"
	docker compose exec api uv run alembic revision --autogenerate -m "$(MSG)"
	@echo "$(GREEN)✓ Migration created$(NC)"

migrate-down: ## Rollback last migration
	@echo "$(YELLOW)Rolling back last migration...$(NC)"
	docker compose exec api uv run alembic downgrade -1
	@echo "$(GREEN)✓ Migration rolled back$(NC)"

migrate-history: ## Show migration history
	@echo "$(BLUE)Migration History:$(NC)"
	docker compose exec api uv run alembic history

migrate-current: ## Show current migration version
	@echo "$(BLUE)Current Migration:$(NC)"
	docker compose exec api uv run alembic current

seed: ## Seed database with sample data
	@echo "$(BLUE)Seeding database...$(NC)"
	docker compose exec api uv run python scripts/seed.py
	@echo "$(GREEN)✓ Database seeded$(NC)"

vectorize: ## Vectorize all patient notes for RAG Q&A
	@echo "$(BLUE)Vectorizing patient notes...$(NC)"
	docker compose exec api uv run python scripts/vectorize_notes.py
	@echo "$(GREEN)✓ Notes vectorized$(NC)"

vectorize-patient: ## Vectorize notes for a specific patient (usage: make vectorize-patient PATIENT_ID=xxx)
	@if [ -z "$(PATIENT_ID)" ]; then \
		echo "$(RED)Error: PATIENT_ID is required. Usage: make vectorize-patient PATIENT_ID='patient-id'$(NC)"; \
		exit 1; \
	fi
	@echo "$(BLUE)Vectorizing notes for patient $(PATIENT_ID)...$(NC)"
	docker compose exec api uv run python scripts/vectorize_notes.py --patient-id "$(PATIENT_ID)"
	@echo "$(GREEN)✓ Patient notes vectorized$(NC)"

vectorize-dry-run: ## Dry run vectorization (see what would be vectorized)
	@echo "$(BLUE)Running vectorization dry run...$(NC)"
	docker compose exec api uv run python scripts/vectorize_notes.py --dry-run

db-shell: ## Open PostgreSQL shell
	@echo "$(BLUE)Opening database shell...$(NC)"
	docker compose exec db psql -U healthcare_user -d healthcare_db

db-reset: down-v up-d migrate seed ## Reset database (stop, remove volumes, start, migrate, seed)
	@echo "$(GREEN)✓ Database reset complete$(NC)"

##@ Development

shell: ## Open a shell in the API container
	@echo "$(BLUE)Opening shell in API container...$(NC)"
	docker compose exec api /bin/bash

shell-root: ## Open a root shell in the API container
	@echo "$(BLUE)Opening root shell in API container...$(NC)"
	docker compose exec -u root api /bin/bash

python: ## Open Python REPL in the API container
	@echo "$(BLUE)Opening Python REPL...$(NC)"
	docker compose exec api uv run python

##@ Testing & Quality

test: ## Run all tests
	@echo "$(BLUE)Running tests...$(NC)"
	docker compose exec api uv run pytest -v

test-cov: ## Run tests with coverage report
	@echo "$(BLUE)Running tests with coverage...$(NC)"
	docker compose exec api uv run pytest --cov=app --cov-report=term-missing --cov-report=html
	@echo "$(GREEN)✓ Coverage report generated in htmlcov/$(NC)"

test-watch: ## Run tests in watch mode
	@echo "$(BLUE)Running tests in watch mode...$(NC)"
	docker compose exec api uv run pytest-watch

lint: ## Run linter (ruff check)
	@echo "$(BLUE)Running linter...$(NC)"
	docker compose exec api uv run ruff check .

lint-fix: ## Run linter and fix issues automatically
	@echo "$(BLUE)Running linter with auto-fix...$(NC)"
	docker compose exec api uv run ruff check --fix .

format: ## Format code with ruff
	@echo "$(BLUE)Formatting code...$(NC)"
	docker compose exec api uv run ruff format .
	@echo "$(GREEN)✓ Code formatted$(NC)"

format-check: ## Check if code is formatted correctly
	@echo "$(BLUE)Checking code formatting...$(NC)"
	docker compose exec api uv run ruff format --check .

pre-commit: ## Run pre-commit hooks on all files
	@echo "$(BLUE)Running pre-commit hooks...$(NC)"
	uv run pre-commit run --all-files
	@echo "$(GREEN)✓ Pre-commit hooks passed$(NC)"

pre-commit-install: ## Install pre-commit hooks
	@echo "$(BLUE)Installing pre-commit hooks...$(NC)"
	uv run pre-commit install
	@echo "$(GREEN)✓ Pre-commit hooks installed$(NC)"

check: lint format-check test ## Run all checks (lint, format, test)
	@echo "$(GREEN)✓ All checks passed$(NC)"

ci-local: ## Simulate CI pipeline locally (same as GitHub Actions)
	@echo "$(BLUE)╔══════════════════════════════════════════════════════════╗$(NC)"
	@echo "$(BLUE)║  Running CI Pipeline Locally                            ║$(NC)"
	@echo "$(BLUE)╚══════════════════════════════════════════════════════════╝$(NC)"
	@echo ""
	@echo "$(BLUE)[1/3] Code Quality$(NC)"
	@echo "$(BLUE)Running Ruff linter (same as CI)...$(NC)"
	@docker compose exec api uv run ruff check . || (echo "$(RED)✗ Linter failed$(NC)" && exit 1)
	@echo "$(GREEN)✓ Linter passed$(NC)"
	@echo ""
	@echo "$(BLUE)Checking code formatting (same as CI)...$(NC)"
	@docker compose exec api uv run ruff format --check . || (echo "$(RED)✗ Formatter check failed$(NC)" && exit 1)
	@echo "$(GREEN)✓ Formatter check passed$(NC)"
	@echo ""
	@echo "$(BLUE)[2/3] Testing$(NC)"
	@echo "$(BLUE)Running tests with coverage (same as CI)...$(NC)"
	@docker compose exec api uv run pytest --cov=app --cov-report=term-missing -v || (echo "$(RED)✗ Tests failed$(NC)" && exit 1)
	@echo "$(GREEN)✓ Tests passed$(NC)"
	@echo ""
	@echo "$(BLUE)[3/3] Smoke Test$(NC)"
	@echo "$(BLUE)Testing health endpoint...$(NC)"
	@curl -s http://localhost:8000/health | grep -q '"status":"ok"' || (echo "$(RED)✗ Health check failed$(NC)" && exit 1)
	@echo "$(GREEN)✓ Health check passed$(NC)"
	@echo ""
	@echo "$(GREEN)╔══════════════════════════════════════════════════════════╗$(NC)"
	@echo "$(GREEN)║  ✓ CI Pipeline Passed - Ready to Push!                  ║$(NC)"
	@echo "$(GREEN)╚══════════════════════════════════════════════════════════╝$(NC)"

##@ Local Development (without Docker)

local-install: dev-install ## Install dependencies for local development
	@echo "$(GREEN)✓ Ready for local development$(NC)"
	@echo "$(YELLOW)Activate virtual environment: source .venv/bin/activate$(NC)"

local-migrate: ## Run migrations locally
	@echo "$(BLUE)Running migrations locally...$(NC)"
	uv run alembic upgrade head

local-test: ## Run tests locally
	@echo "$(BLUE)Running tests locally...$(NC)"
	uv run pytest -v

local-run: ## Run API server locally
	@echo "$(BLUE)Starting API server locally...$(NC)"
	@echo "$(YELLOW)Make sure PostgreSQL is running!$(NC)"
	uv run uvicorn app.main:app --reload

local-lint: ## Run linter locally
	uv run ruff check .

local-format: ## Format code locally
	uv run ruff format .

local-pre-commit: ## Run pre-commit locally
	uv run pre-commit run --all-files

##@ Cleanup

clean: ## Remove Python cache files and test artifacts
	@echo "$(BLUE)Cleaning up...$(NC)"
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete 2>/dev/null || true
	find . -type f -name "*.pyo" -delete 2>/dev/null || true
	find . -type d -name "*.egg-info" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name ".pytest_cache" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name ".ruff_cache" -exec rm -rf {} + 2>/dev/null || true
	rm -rf htmlcov/ .coverage 2>/dev/null || true
	@echo "$(GREEN)✓ Cleanup complete$(NC)"

clean-all: clean down-v ## Remove all generated files, containers, and volumes
	@echo "$(RED)Removing all generated files...$(NC)"
	rm -rf .venv/ 2>/dev/null || true
	@echo "$(GREEN)✓ Deep cleanup complete$(NC)"

##@ Production

prod-build: ## Build production Docker image
	@echo "$(BLUE)Building production image...$(NC)"
	docker build -f Dockerfile.prod -t healthcare-api:prod .
	@echo "$(GREEN)✓ Production image built$(NC)"

prod-run: ## Run production Docker image
	@echo "$(BLUE)Starting production container...$(NC)"
	@if [ ! -f .env ]; then \
		echo "$(RED)Error: .env file not found$(NC)"; \
		exit 1; \
	fi
	docker run -p 8000:8000 --env-file .env healthcare-api:prod

##@ Quick Start

quickstart: setup up-d migrate ## Quick start - setup, start services, and run migrations
	@echo ""
	@echo "$(GREEN)╔════════════════════════════════════════════════════════════╗$(NC)"
	@echo "$(GREEN)║  🎉 Healthcare Data API is ready!                         ║$(NC)"
	@echo "$(GREEN)╠════════════════════════════════════════════════════════════╣$(NC)"
	@echo "$(GREEN)║  📚 API Documentation: http://localhost:8000/docs          ║$(NC)"
	@echo "$(GREEN)║  🏥 Health Check:      http://localhost:8000/health        ║$(NC)"
	@echo "$(GREEN)║  📖 ReDoc:             http://localhost:8000/redoc         ║$(NC)"
	@echo "$(GREEN)╠════════════════════════════════════════════════════════════╣$(NC)"
	@echo "$(GREEN)║  Useful commands:                                          ║$(NC)"
	@echo "$(GREEN)║    make logs       - View logs                             ║$(NC)"
	@echo "$(GREEN)║    make test       - Run tests                             ║$(NC)"
	@echo "$(GREEN)║    make shell      - Open container shell                  ║$(NC)"
	@echo "$(GREEN)║    make down       - Stop services                         ║$(NC)"
	@echo "$(GREEN)║    make help       - Show all commands                     ║$(NC)"
	@echo "$(GREEN)╚════════════════════════════════════════════════════════════╝$(NC)"
	@echo ""

dev: quickstart ## Alias for quickstart

##@ Information

info: ## Show project information
	@echo "$(BLUE)╔════════════════════════════════════════════════════════════╗$(NC)"
	@echo "$(BLUE)║  Healthcare Data Processing API                            ║$(NC)"
	@echo "$(BLUE)╠════════════════════════════════════════════════════════════╣$(NC)"
	@echo "$(BLUE)║  Version: 0.1.0                                            ║$(NC)"
	@echo "$(BLUE)║  Python: 3.13                                              ║$(NC)"
	@echo "$(BLUE)║  Framework: FastAPI                                        ║$(NC)"
	@echo "$(BLUE)║  Database: PostgreSQL 16                                   ║$(NC)"
	@echo "$(BLUE)║  Package Manager: UV                                       ║$(NC)"
	@echo "$(BLUE)╚════════════════════════════════════════════════════════════╝$(NC)"
	@echo ""
	@echo "$(YELLOW)Project Structure:$(NC)"
	@echo "  app/          - Application source code"
	@echo "  tests/        - Test suite"
	@echo "  alembic/      - Database migrations"
	@echo "  scripts/      - Utility scripts (seed.py, vectorize_notes.py)"
	@echo "  medical-notes/ - Sample SOAP notes"
	@echo ""
	@echo "$(YELLOW)Quick Commands:$(NC)"
	@echo "  make quickstart - Get started immediately"
	@echo "  make dev        - Start development environment"
	@echo "  make vectorize  - Vectorize notes for RAG Q&A"
	@echo "  make help       - Show all available commands"
