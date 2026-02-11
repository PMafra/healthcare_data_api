# Healthcare Data Processing API

A production-ready FastAPI backend application for managing and processing healthcare data and medical records.

> **🚀 New to the project?** Check out [QUICKSTART.md](QUICKSTART.md) to get running in 30 seconds!

## 📋 Table of Contents

- [Overview](#overview)
- [Features](#features)
- [Quick Start](#quick-start)
- [API Endpoints](#api-endpoints)
- [Development](#development)
- [Testing](#testing)
- [Monitoring](#monitoring)
- [Deployment](#deployment)
- [Security](#security)
- [Contributing](#contributing)

## 🎯 Overview

This API provides comprehensive healthcare data management capabilities including:
- Patient record management (CRUD operations)
- Medical note storage and retrieval
- AI-powered patient summary generation
- Complete containerization with Docker
- Production-ready monitoring and observability

Built with modern best practices:
- **Backend**: Python 3.13 + FastAPI
- **Database**: PostgreSQL 16 with pgvector
- **Package Manager**: UV (fast, modern Python package manager)
- **Testing**: Pytest with 91% code coverage
- **CI/CD**: GitHub Actions
- **Monitoring**: Prometheus metrics

## 🚀 Features

### Core Features (Per Challenge Requirements)

#### Part 1: Backend Foundation
- ✅ **Health Check**: `GET /health` endpoint
- ✅ **Patient Management**: Full CRUD operations
  - List patients with pagination
  - Get, create, update, delete individual patients
  - Database schema: patients (id, name, date_of_birth, mrn)
- ✅ **Error Handling**: Comprehensive validation and error responses
- ✅ **API Documentation**: Interactive Swagger UI and ReDoc
- ✅ **Stretch Goals**:
  - Sorting on list endpoint (by name, DOB, creation date)
  - Fuzzy search filtering
  - Request logging middleware

#### Part 2: Patient Notes
- ✅ **Note Upload**: `POST /patients/{id}/notes` with timestamp and content
- ✅ **Note Listing**: `GET /patients/{id}/notes` with pagination
- ✅ **Note Deletion**: `DELETE /patients/{id}/notes/{note_id}`
- ✅ **Stretch Goals**:
  - File attachment support (PDFs, images)
  - Note type classification (SOAP, PROGRESS, ADMISSION, etc.)
  - Structured data collection (JSON extra_data field)

#### Part 3: Patient Summary Generation
- ✅ **Summary Endpoint**: `GET /patients/{id}/summary`
- ✅ **Patient Identifiers**: Includes name, age, MRN in summary
- ✅ **Clinical Narrative**: Synthesizes diagnoses, medications, observations
- ✅ **Dual-Mode Operation**:
  - LLM-based (OpenAI) when API key provided
  - Heuristic fallback (SOAP parsing) when no API key

#### Part 4: Containerization & Deployment
- ✅ **Docker**: Production and development Dockerfiles
- ✅ **Docker Compose**: Complete local environment (app + database)
- ✅ **Environment Config**: `.env` files with example template
- ✅ **Database Initialization**: Automated migrations + seed script
- ✅ **Documentation**: Comprehensive README and QUICKSTART
- ✅ **Stretch Goals**:
  - Dev/production configurations
  - CI pipeline (GitHub Actions)
  - Prometheus monitoring
  - Automated testing

### Extra Features (Beyond Requirements)

- 🔐 **Authentication System**: JWT-based auth with access/refresh tokens
- 🤖 **RAG Q&A**: Ask natural language questions about patients using vector search (requires OpenAI API key)
- 📊 **Monitoring**: Prometheus metrics for requests, latency, and application performance
- 🔧 **Developer Tools**: Makefile with 40+ commands, pre-commit hooks
- 📦 **Modern Tooling**: UV package manager, Ruff linter/formatter

## 🚀 Quick Start

### Prerequisites

- Docker and Docker Compose
- Make (optional, but recommended)

### One-Command Setup

```bash
make quickstart
```

This command will:
1. Copy `.env.example` to `.env`
2. Start PostgreSQL database
3. Start FastAPI application
4. Run database migrations automatically
5. Display all important URLs

The API will be available at:
- **API**: http://localhost:8000
- **Interactive Docs**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

### Manual Setup

```bash
# 1. Copy environment configuration
cp .env.example .env

# 2. Start services
docker compose up

# API is now running at http://localhost:8000
```

### Verify Installation

```bash
curl http://localhost:8000/health
# Expected: {"status": "ok"}
```

## 📚 API Endpoints

### Health Check
- `GET /health` - Check API and database health
  - Response: `{"status": "ok"}`

### Patients (Authentication Required)

**List Patients** (with pagination, sorting, search)
```bash
GET /patients?skip=0&limit=10&sort_by=name&sort_dir=asc&q=john
```

**Get Patient**
```bash
GET /patients/{id}
```

**Create Patient**
```bash
POST /patients
Content-Type: application/json

{
  "name": "John Doe",
  "date_of_birth": "1980-05-15",
  "mrn": "MRN-001"
}
```

**Update Patient**
```bash
PUT /patients/{id}
Content-Type: application/json

{
  "name": "John Smith"
}
```

**Delete Patient**
```bash
DELETE /patients/{id}
```

### Patient Notes (Authentication Required)

**Create Note**
```bash
POST /patients/{id}/notes
Content-Type: application/json

{
  "taken_at": "2024-01-15T10:30:00Z",
  "content": "Patient reports improvement...",
  "note_type": "SOAP",
  "file_path": "/uploads/note.pdf",
  "file_type": "application/pdf",
  "extra_data": {"vitals": {"bp": "120/80"}}
}
```

**List Notes**
```bash
GET /patients/{id}/notes?skip=0&limit=10&note_type=SOAP
```

**Delete Note**
```bash
DELETE /patients/{id}/notes/{note_id}
```

### Patient Summary (Authentication Required)

**Generate Summary**
```bash
GET /patients/{id}/summary
```

Response includes:
- Patient information (id, name, DOB, MRN, age)
- Generated summary text
- Source notes count
- Generator type (llm or heuristic)
- Generation timestamp

### Authentication (Extra Feature)

**Register**
```bash
POST /auth/register
Content-Type: application/json

{
  "email": "user@example.com",
  "password": "SecurePassword123!"
}
```

**Login**
```bash
POST /auth/token
Content-Type: application/x-www-form-urlencoded

username=user@example.com&password=SecurePassword123!
```

Returns:
```json
{
  "access_token": "eyJ...",
  "refresh_token": "eyJ...",
  "token_type": "bearer"
}
```

**Use Token**
```bash
curl -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  http://localhost:8000/patients
```

### RAG Q&A (Extra Feature)

**Ask Question About Patient**
```bash
POST /patients/{id}/ask
Authorization: Bearer YOUR_ACCESS_TOKEN
Content-Type: application/json

{
  "question": "What medications is the patient on?",
  "top_k": 3
}
```

**⚠️ Requirements:**
- OpenAI API key must be configured (`OPENAI_API_KEY` in `.env`)
- Notes must be vectorized first using `scripts/vectorize_notes.py`
- Without an API key, this endpoint returns `503 Service Unavailable`

**Vectorize Notes:**
```bash
# Vectorize all patient notes (creates embeddings)
docker compose exec api uv run python scripts/vectorize_notes.py
```

### Monitoring

**Prometheus Metrics**
```bash
GET /metrics
```

Returns metrics in Prometheus format:
- HTTP request count and latency by endpoint
- Application-specific metrics (summary generation, RAG latency)
- Python runtime metrics (GC, memory, CPU)

## 🛠️ Development

### Using Make (Recommended)

```bash
make help           # Show all available commands
make up-d           # Start services in background
make logs           # View logs
make shell          # Open container shell
make test           # Run tests
make lint           # Run linter
make format         # Format code
make db-shell       # Open PostgreSQL shell
make seed           # Seed database with sample data
make down           # Stop services
```

### Environment Variables

Key configuration in `.env`:

```bash
# Database
DATABASE_URL=postgresql://healthcare_user:healthcare_pass@db:5432/healthcare_db

# JWT Authentication (Extra)
JWT_SECRET=your-secret-key-change-in-production
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# OpenAI Integration (Optional - for LLM summaries)
OPENAI_API_KEY=sk-...
OPENAI_MODEL=gpt-4o-mini

# Application
APP_ENV=local
API_HOST=0.0.0.0
API_PORT=8000
```

### Database Migrations

```bash
# Run migrations
docker compose exec api uv run alembic upgrade head

# Create new migration
docker compose exec api uv run alembic revision --autogenerate -m "Description"

# View migration history
docker compose exec api uv run alembic history
```

### Seeding Sample Data

```bash
# Using make
make seed

# Or directly
docker compose exec api uv run python scripts/seed.py
```

This creates:
- Demo user account
- Sample patient
- Sample medical notes in SOAP format

## 🧪 Testing

### Run All Tests

```bash
# Using make
make test

# With coverage
make test-cov

# Or directly
docker compose exec api uv run pytest -v
```

### Test Coverage

Current test coverage: **91%** (84 tests passing)

```bash
# Generate HTML coverage report
docker compose exec api uv run pytest --cov=app --cov-report=html

# View report
open htmlcov/index.html
```

### Test Categories

- Authentication tests (17 tests)
- Health check tests (2 tests)
- Patient CRUD tests (14 tests)
- Patient notes tests (15 tests)
- Summary generation tests (17 tests)
- RAG Q&A tests (13 tests)
- Metrics tests (6 tests)

## 📊 Monitoring & Observability

### Prometheus Metrics

Access metrics at `GET /metrics`:

**Available Metrics:**
- `http_requests_total` - Total requests by method, endpoint, status
- `http_request_duration_seconds` - Request latency histogram
- `summary_generation_duration_seconds` - Summary generation latency
- `rag_question_duration_seconds` - RAG Q&A latency
- Python runtime metrics (GC, memory, CPU)

### Local Prometheus Setup (Optional)

1. Create `prometheus.yml`:
```yaml
global:
  scrape_interval: 15s

scrape_configs:
  - job_name: 'healthcare-api'
    static_configs:
      - targets: ['host.docker.internal:8000']
```

2. Run Prometheus:
```bash
docker run -d --name prometheus -p 9090:9090 \
  -v $(pwd)/prometheus.yml:/etc/prometheus/prometheus.yml \
  prom/prometheus
```

3. Access: http://localhost:9090

## 🐳 Docker Commands

### Basic Operations

```bash
# Start services
docker compose up          # Foreground
docker compose up -d       # Background

# View logs
docker compose logs -f api

# Stop services
docker compose down

# Rebuild
docker compose up --build

# Clean restart
docker compose down -v
docker compose up --build
```

### Production Build

```bash
# Build production image
docker build -f Dockerfile.prod -t healthcare-api:prod .

# Run production image
docker run -p 8000:8000 --env-file .env healthcare-api:prod
```

## 🔒 Security

### Important Security Notes

⚠️ **This is a development setup** - Do NOT use in production without:

1. **Change all default secrets** (JWT_SECRET, database passwords)
2. **Enable HTTPS/TLS** for all connections
3. **Configure CORS** properly (restrict allowed origins)
4. **Implement rate limiting** on authentication and API endpoints
5. **Use environment-specific secrets management** (AWS Secrets Manager, Vault)
6. **Enable database SSL** connections
7. **Add WAF** (Web Application Firewall)
8. **Implement comprehensive logging** and monitoring
9. **Review and apply** [SECURITY.md](SECURITY.md) checklist

### Security Contact

For security vulnerabilities, see [SECURITY.md](SECURITY.md#reporting-a-vulnerability)

## 🔍 Troubleshooting

### Port Already in Use

```bash
# Kill process on port 8000
lsof -ti:8000 | xargs kill

# Or change port in .env
API_PORT=8001
```

### Database Connection Issues

```bash
# Check database status
docker compose ps
docker compose logs db

# Reset database
make db-reset
```

### Migration Errors

```bash
# Rollback last migration
docker compose exec api uv run alembic downgrade -1

# Or reset completely
make down-v
make up-d
make migrate
```

### Clean Start

```bash
make clean-all  # Remove all cache and volumes
make quickstart # Fresh setup
```

## 📝 Code Quality

### Linting and Formatting

```bash
# Format code
make format

# Check linting
make lint

# Auto-fix linting issues
make lint-fix

# Run all checks
make check
```

### Pre-commit Hooks

```bash
# Install hooks
make pre-commit-install

# Run manually
make pre-commit
```

## 🤝 Contributing

### Development Workflow

1. Create a branch for your feature
2. Make your changes
3. Run tests: `make test`
4. Run linting: `make lint`
5. Run formatter: `make format`
6. Commit your changes
7. Push and create a pull request

### Running CI Locally

```bash
# Simulate the exact CI pipeline
make ci-local
```

This runs the same checks as GitHub Actions:
- Linting
- Formatting
- Tests with coverage
- Smoke tests

## 📄 License

This project is created as part of a technical assessment.

## 📚 Additional Documentation

- [QUICKSTART.md](QUICKSTART.md) - Get started in 30 seconds
- [SECURITY.md](SECURITY.md) - Security policy and best practices
- API Documentation:
  - Interactive: http://localhost:8000/docs
  - ReDoc: http://localhost:8000/redoc
  - OpenAPI JSON: http://localhost:8000/openapi.json

## 🎯 Project Status

### Completed Features

- ✅ Part 1: FastAPI Backend Foundation (including all stretch goals)
- ✅ Part 2: Patient Notes (including all stretch goals)
- ✅ Part 3: Patient Summary Generation
- ✅ Part 4: Containerization & Deployment (including stretch goals)

### Test Coverage

- **91% overall coverage**
- **84 tests passing**
- **3 tests skipped** (require PostgreSQL with pgvector)

### Technology Stack

- **Language**: Python 3.13
- **Framework**: FastAPI 0.115+
- **Database**: PostgreSQL 16 + pgvector
- **ORM**: SQLAlchemy 2.0
- **Migrations**: Alembic
- **Authentication**: JWT (python-jose)
- **Testing**: Pytest
- **Code Quality**: Ruff (linter + formatter)
- **Package Manager**: UV
- **Containerization**: Docker + Docker Compose
- **CI/CD**: GitHub Actions
- **Monitoring**: Prometheus

---

**For questions or issues**, please check:
1. This README and [QUICKSTART.md](QUICKSTART.md)
2. API documentation at `/docs`
3. Application logs: `docker compose logs api`
4. Database status: `docker compose logs db`
