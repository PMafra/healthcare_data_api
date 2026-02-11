# Healthcare Data Processing API

A robust FastAPI backend application for managing and processing healthcare data and medical records. This API provides comprehensive patient management, medical note handling, and AI-powered patient summary generation.

> **🚀 New to the project?** Check out [QUICKSTART.md](QUICKSTART.md) to get running in 30 seconds!
> **✅ Part 0 Complete!** See [PART_0_COMPLETE.md](PART_0_COMPLETE.md) for implementation details.

## 🚀 Features

- **Authentication & Authorization**:
  - JWT-based authentication with access and refresh tokens
  - User registration and login
  - Token refresh mechanism
  - Protected endpoints
- **Patient Management**:
  - Full CRUD operations for patient records
  - Pagination, sorting, and search capabilities
  - Unique MRN (Medical Record Number) validation
- **Patient Notes Management**:
  - Create, list, and delete patient medical notes
  - Notes ordered by timestamp (most recent first)
  - Pagination support for large note histories
  - Notes cascade delete with patient
  - **Part 2 Stretch Goals Implemented:**
    - ✅ **Note type classification** (SOAP, PROGRESS, ADMISSION, DISCHARGE, etc.)
    - ✅ **File attachment support** (path and MIME type for PDFs, images, etc.)
    - ✅ **Structured data collection** (JSON metadata for vitals, lab results, etc.)
    - ✅ **Filter notes by type** (query parameter support)
- **Patient Summary Generation**:
  - AI-powered clinical summaries from patient notes
  - Dual-mode operation: LLM (OpenAI) or heuristic fallback
  - SOAP note parsing and structured data extraction
  - Timeline analysis and medication tracking
  - Works without external API keys (heuristic mode)
- **RAG-based Patient Q&A** (Part 3.X Extra):
  - Natural language question answering about patients
  - Vector similarity search using PostgreSQL with pgvector extension
  - SOAP-aware chunking strategy for semantic preservation
  - Dual-mode answer generation: LLM or heuristic fallback
  - Source attribution with similarity scores
  - Manual vectorization script for existing notes
- **Data Seeding**:
  - Automatic seeding with demo data
  - Sample SOAP notes from medical records
- **Request Logging**:
  - Automatic request/response logging with latency tracking
  - Structured logging with method, path, status, and timing
- **Database Migrations**: Automated database schema management with Alembic
- **Docker Support**: Complete containerized setup with Docker Compose
- **API Documentation**: Interactive API docs with Swagger UI and ReDoc
- **CI/CD Pipeline**: Automated testing and code quality checks with GitHub Actions
- **Pre-commit Hooks**: Automatic code quality checks before committing
- **Code Quality**: Ruff linter and formatter with comprehensive rules
- **High Test Coverage**: 98% code coverage with 65 comprehensive tests

## 📋 Prerequisites

- Docker and Docker Compose (recommended)
- OR Python 3.13+ with UV package manager

## 🏃 Quick Start

### Using Make (Recommended - Easiest Way!)

**Get started in one command:**

```bash
make quickstart
```

This single command will:
- ✅ Copy `.env.example` to `.env`
- ✅ Generate lockfile (`uv.lock`)
- ✅ Start PostgreSQL database
- ✅ Start FastAPI application
- ✅ Run database migrations
- ✅ Show you all important URLs

**That's it!** Your API is now running at:
- 🏥 **API**: http://localhost:8000
- 📚 **Docs**: http://localhost:8000/docs
- 📖 **ReDoc**: http://localhost:8000/redoc

**Common commands:**
```bash
make help          # Show all available commands
make logs          # View application logs
make test          # Run tests
make shell         # Open container shell
make ci-local      # Simulate CI pipeline locally
make down          # Stop services
```

See the [Makefile Commands](#makefile-commands) section below for all available commands.

### Using Docker Compose (Manual Setup)

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd healthcare_data_api
   ```

2. **Copy environment configuration**
   ```bash
   cp .env.example .env
   ```

3. **Start the application**
   ```bash
   docker compose up
   ```

   This will:
   - Start PostgreSQL database
   - Run database migrations automatically
   - Start the FastAPI application on http://localhost:8000

4. **Verify the application is running**
   ```bash
   curl http://localhost:8000/health
   ```

   Expected response:
   ```json
   {"status": "ok"}
   ```

5. **Access API documentation**
   - Swagger UI: http://localhost:8000/docs
   - ReDoc: http://localhost:8000/redoc
   - OpenAPI JSON: http://localhost:8000/openapi.json

### Local Development (Without Docker)

1. **Install UV package manager**

   Using the official installer (recommended):
   ```bash
   # macOS and Linux
   curl -LsSf https://astral.sh/uv/install.sh | sh

   # Windows
   powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
   ```

   Or with pip:
   ```bash
   pip install uv
   ```

   See the [UV documentation](https://docs.astral.sh/uv/) for more installation options.

2. **Install dependencies**
   ```bash
   # UV will automatically create a virtual environment and install dependencies
   uv sync --dev

   # Activate the virtual environment (optional, uv run handles this automatically)
   source .venv/bin/activate  # On Windows: .venv\Scripts\activate
   ```

3. **Start PostgreSQL** (ensure it's running locally or via Docker)
   ```bash
   docker run -d \
     --name healthcare_db \
     -e POSTGRES_USER=healthcare_user \
     -e POSTGRES_PASSWORD=healthcare_pass \
     -e POSTGRES_DB=healthcare_db \
     -p 5432:5432 \
     postgres:16-alpine
   ```

4. **Configure environment**
   ```bash
   cp .env.example .env
   # Edit .env and update DATABASE_URL for local PostgreSQL
   ```

5. **Run migrations**
   ```bash
   uv run alembic upgrade head
   ```

6. **Start the API server**
   ```bash
   uv run uvicorn app.main:app --reload
   ```

## 🧪 Testing

### Run all tests
```bash
uv run pytest
```

### Run with coverage
```bash
uv run pytest --cov=app --cov-report=html
```

### Run specific test file
```bash
uv run pytest tests/test_health.py -v
```

## 📁 Project Structure

```
healthcare_data_api/
├── app/                        # Application source code
│   ├── __init__.py
│   ├── main.py                # FastAPI application entry point
│   ├── config.py              # Configuration management
│   ├── database.py            # Database connection and session
│   └── routers/               # API route handlers
│       ├── __init__.py
│       └── health.py          # Health check endpoint
├── alembic/                   # Database migrations
│   ├── versions/              # Migration scripts
│   ├── env.py                 # Alembic environment config
│   └── script.py.mako         # Migration template
├── scripts/                   # Utility scripts
│   ├── __init__.py
│   └── seed.py                # Database seeding script
├── tests/                     # Test suite
│   ├── __init__.py
│   ├── conftest.py            # Pytest fixtures
│   └── test_health.py         # Health endpoint tests
├── medical-notes/             # Sample SOAP format medical notes
├── .dockerignore              # Docker ignore rules
├── .env.example               # Example environment variables
├── .gitignore                 # Git ignore rules
├── alembic.ini                # Alembic configuration
├── docker-compose.yml         # Docker Compose configuration
├── Dockerfile                 # Docker image (development)
├── Dockerfile.prod            # Docker image (production optimized)
├── pyproject.toml             # Python project configuration
└── README.md                  # This file
```

## 🔧 Configuration

The application is configured via environment variables. Copy `.env.example` to `.env` and customize as needed:

### Application Settings
- `APP_ENV`: Environment name (local, production)
- `API_HOST`: API server host (default: 0.0.0.0)
- `API_PORT`: API server port (default: 8000)

### Database Settings
- `DATABASE_URL`: PostgreSQL connection string
  - Format: `postgresql://user:password@host:port/database`
  - Default: `postgresql://healthcare_user:healthcare_pass@db:5432/healthcare_db`

### JWT Authentication
- `JWT_SECRET`: Secret key for JWT token signing (change in production!)
- `JWT_ALGORITHM`: JWT algorithm (default: HS256)
- `ACCESS_TOKEN_EXPIRE_MINUTES`: Token expiration time (default: 30)

### OpenAI Integration (Optional)
- `OPENAI_API_KEY`: OpenAI API key for LLM-based summary generation and RAG Q&A
  - Leave empty to use heuristic fallback for both features
- `OPENAI_MODEL`: OpenAI model to use (default: gpt-4o-mini)
  - Recommended models: gpt-4o-mini, gpt-4o, gpt-3.5-turbo
  - Used for both summary generation and RAG answer generation

## 🛠️ Development

### Makefile Commands

This project includes a comprehensive Makefile that simplifies all common development tasks. Run `make help` to see all available commands.

#### Quick Reference

**Setup & Installation:**
```bash
make setup           # Initial project setup
make install         # Install dependencies
make dev-install     # Install with dev dependencies
```

**Docker Operations:**
```bash
make up              # Start services (foreground)
make up-d            # Start services (background)
make down            # Stop services
make restart         # Restart services
make build           # Build Docker images
make logs            # Show logs from all services
make logs-api        # Show API logs only
make status          # Show service status
make health          # Check API health
```

**Database Operations:**
```bash
make migrate                        # Run migrations
make migrate-create MSG="message"   # Create new migration
make migrate-down                   # Rollback last migration
make migrate-history                # Show migration history
make seed                           # Seed database with sample data
make db-shell                       # Open PostgreSQL shell
make db-reset                       # Reset database completely
```

**Development:**
```bash
make shell           # Open shell in API container
make python          # Open Python REPL
```

**Testing & Quality:**
```bash
make test            # Run all tests
make test-cov        # Run tests with coverage
make lint            # Run linter
make lint-fix        # Run linter and fix issues
make format          # Format code
make check           # Run all checks (lint + format + test)
make pre-commit      # Run pre-commit hooks
```

**Local Development (without Docker):**
```bash
make local-install   # Install dependencies locally
make local-run       # Run API locally
make local-test      # Run tests locally
make local-migrate   # Run migrations locally
```

**Cleanup:**
```bash
make clean           # Remove cache files
make clean-all       # Remove everything (including volumes)
```

**Quick Start:**
```bash
make quickstart      # Complete setup and start (recommended!)
make dev             # Alias for quickstart
make info            # Show project information
```

### Working with UV

This project uses [UV](https://docs.astral.sh/uv/), an extremely fast Python package manager written in Rust. UV is 10-100x faster than pip and provides a modern project-based workflow.

#### Key UV Commands

**Managing dependencies:**
```bash
# Sync dependencies (install/update based on pyproject.toml and uv.lock)
uv sync --dev

# Add a new dependency
uv add fastapi

# Add a development dependency
uv add --dev pytest

# Remove a dependency
uv remove package-name

# Update dependencies and regenerate lockfile
uv lock --upgrade
```

**Running commands:**
```bash
# Run any command in the project environment
uv run python scripts/seed.py
uv run pytest
uv run alembic upgrade head
uv run uvicorn app.main:app --reload

# Or activate the virtual environment
source .venv/bin/activate
python scripts/seed.py
pytest
```

**Lockfile management:**
```bash
# Generate/update lockfile
uv lock

# Sync environment with lockfile
uv sync --frozen  # Use exact versions from lockfile
```

For more information, see the [UV documentation](https://docs.astral.sh/uv/).

### Database Migrations

Create a new migration:
```bash
uv run alembic revision --autogenerate -m "Description of changes"
```

Apply migrations:
```bash
uv run alembic upgrade head
```

Rollback migration:
```bash
uv run alembic downgrade -1
```

Check current migration:
```bash
uv run alembic current
```

### Code Quality

Format code with Ruff:
```bash
uv run ruff format .
```

Lint code:
```bash
uv run ruff check .
```

Fix linting issues automatically:
```bash
uv run ruff check --fix .
```

### Pre-commit Hooks

Pre-commit hooks automatically run code quality checks before each commit.

Install hooks:
```bash
make pre-commit-install
# or
uv run pre-commit install
```

Run hooks manually:
```bash
make pre-commit
# or
uv run pre-commit run --all-files
```

The hooks include:
- Ruff linter (with auto-fix)
- Ruff formatter
- YAML/TOML/JSON validation
- Trailing whitespace removal
- End-of-file fixer
- Large file detection
- Private key detection

### CI/CD Pipeline

The project uses GitHub Actions for continuous integration. The pipeline runs on every push and pull request to the `main` branch.

**CI Jobs:**
1. **Code Quality** - Linting and formatting checks
2. **Testing** - Unit and integration tests with coverage
3. **Smoke Test** - End-to-end Docker deployment test

See [docs/CI_CD.md](docs/CI_CD.md) for detailed CI/CD documentation.

### Seeding Sample Data

```bash
uv run python scripts/seed.py
```

### Quick Demo Script

A comprehensive demo script is available to test all API features:

```bash
# Make sure the API is running
make up-d

# Run the demo script
./scripts/demo.sh
```

The demo script will:
1. Check API health
2. Register a demo user
3. Login and obtain access token
4. Create a patient
5. Add patient notes
6. List notes
7. Generate patient summary
8. List all patients
9. Display Prometheus metrics

You can also run it with a custom API URL:
```bash
API_URL=http://localhost:8000 ./scripts/demo.sh
```

### Vectorizing Patient Notes (for RAG Q&A)

The RAG Q&A feature requires patient notes to be vectorized (converted to embeddings) before use. Use the vectorization script:

```bash
# Vectorize all notes for all patients
docker compose run --rm api uv run python scripts/vectorize_notes.py

# Vectorize notes for a specific patient
docker compose run --rm api uv run python scripts/vectorize_notes.py --patient-id "patient-id-here"

# Dry run (see what would be vectorized without actually doing it)
docker compose run --rm api uv run python scripts/vectorize_notes.py --dry-run
```

**Important Notes:**
- Vectorization requires an `OPENAI_API_KEY` for creating embeddings (uses `text-embedding-3-small` model)
- Without an API key, the script will use zero-vector fallback (for testing only)
- The vectorization process is idempotent - re-running it will update existing embeddings
- For production use, consider setting up automatic vectorization via Celery or similar task queue

## 📚 API Endpoints

### Health Check
- `GET /health` - Check API and database health
  - Response: `{"status": "ok"}`

### Authentication
- `POST /auth/register` - Register a new user
  - Body: `{"email": "user@example.com", "password": "password123"}`
  - Response: User object with id, email, created_at
- `POST /auth/token` - Login and get access + refresh tokens
  - Body (form-data): `username=user@example.com&password=password123`
  - Response: `{"access_token": "...", "refresh_token": "...", "token_type": "bearer"}`
- `POST /auth/refresh` - Refresh access token using refresh token
  - Body: `{"refresh_token": "..."}`
  - Response: New access and refresh tokens
- `GET /auth/me` - Get current authenticated user information
  - Headers: `Authorization: Bearer <access_token>`
  - Response: User object
- `POST /auth/logout` - Logout (client-side token removal)
  - Headers: `Authorization: Bearer <access_token>`
  - Response: 204 No Content

### Patients (Requires Authentication)
- `GET /patients` - List all patients with pagination, sorting, and search
  - Query params: `skip`, `limit`, `sort_by`, `sort_dir`, `q` (search)
  - Headers: `Authorization: Bearer <access_token>`
- `GET /patients/{id}` - Get patient by ID
  - Headers: `Authorization: Bearer <access_token>`
- `POST /patients` - Create new patient
  - Body: `{"name": "John Doe", "date_of_birth": "1990-01-15", "mrn": "MRN001"}`
  - Headers: `Authorization: Bearer <access_token>`
- `PUT /patients/{id}` - Update patient
  - Body: Partial patient data
  - Headers: `Authorization: Bearer <access_token>`
- `DELETE /patients/{id}` - Delete patient
  - Headers: `Authorization: Bearer <access_token>`

### Patient Notes (Requires Authentication)
- `POST /patients/{id}/notes` - Create a note for a patient
  - Body: `{"taken_at": "2024-01-15T10:30:00Z", "content": "Patient note content"}`
  - **Stretch Goals Supported:**
    - `note_type` (enum): SOAP, PROGRESS, ADMISSION, DISCHARGE, CONSULTATION, PROCEDURE, OTHER
    - `file_path` (string): Path to attached file (PDF, image, etc.)
    - `file_type` (string): MIME type of attached file
    - `extra_data` (JSON): Structured metadata (vitals, lab results, etc.)
  - Headers: `Authorization: Bearer <access_token>`
- `GET /patients/{id}/notes` - List all notes for a patient with pagination
  - Query params: `skip`, `limit` (notes ordered by `taken_at` descending)
  - **Stretch Goal:** `note_type` (filter by note type)
  - Headers: `Authorization: Bearer <access_token>`
- `DELETE /patients/{id}/notes/{note_id}` - Delete a note
  - Headers: `Authorization: Bearer <access_token>`

### Patient Summary (Requires Authentication)
- `GET /patients/{id}/summary` - Generate a clinical summary for a patient
  - Generates a structured summary from all patient notes
  - Uses LLM (OpenAI) if `OPENAI_API_KEY` is configured, otherwise uses heuristic parsing
  - Response includes:
    - Patient information (id, name, DOB, MRN, age)
    - Generated summary text
    - Source notes count
    - Generator type (llm or heuristic) and model name
    - Generation timestamp
  - Headers: `Authorization: Bearer <access_token>`

### Patient Q&A (RAG) (Requires Authentication)
- `POST /patients/{id}/ask` - Ask natural language questions about a patient
  - Uses Retrieval-Augmented Generation (RAG) to answer questions from patient notes
  - Body: `{"question": "What medications is the patient on?", "top_k": 3}`
  - Query parameters:
    - `question` (required): Natural language question about the patient
    - `top_k` (optional, default: 3, max: 10): Number of relevant note chunks to retrieve
  - Uses LLM (OpenAI) if `OPENAI_API_KEY` is configured, otherwise uses heuristic answer generation
  - Response includes:
    - Patient information (id, name, DOB, MRN)
    - Generated answer
    - Source chunks with snippets, timestamps, and similarity scores
    - Retrieval metadata (provider, embedding model, top_k)
    - Generator metadata (type, model)
    - Generation timestamp
  - Headers: `Authorization: Bearer <access_token>`
  - **Note:** Requires notes to be vectorized first using `scripts/vectorize_notes.py`

### Documentation & Monitoring
- `GET /docs` - Swagger UI interactive documentation
- `GET /redoc` - ReDoc documentation
- `GET /openapi.json` - OpenAPI specification
- `GET /metrics` - Prometheus metrics endpoint
  - Returns metrics in Prometheus format
  - Tracks HTTP request count, latency, and status codes by endpoint
  - Includes Python runtime metrics (GC, memory, CPU)
  - Does not require authentication

### Usage Examples

**1. Register a new user:**
```bash
curl -X POST http://localhost:8000/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email":"user@example.com","password":"password123"}'
```

**2. Login and get tokens:**
```bash
curl -X POST http://localhost:8000/auth/token \
  -d "username=user@example.com&password=password123"
```

**3. Get current user info:**
```bash
TOKEN="your_access_token_here"
curl -X GET http://localhost:8000/auth/me \
  -H "Authorization: Bearer $TOKEN"
```

**4. Create a patient:**
```bash
TOKEN="your_access_token_here"
curl -X POST http://localhost:8000/patients \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"name":"John Doe","date_of_birth":"1990-01-15","mrn":"MRN001"}'
```

**5. List patients with search:**
```bash
TOKEN="your_access_token_here"
curl -X GET "http://localhost:8000/patients?q=John&skip=0&limit=10" \
  -H "Authorization: Bearer $TOKEN"
```

**6. Refresh access token:**
```bash
REFRESH_TOKEN="your_refresh_token_here"
curl -X POST http://localhost:8000/auth/refresh \
  -H "Content-Type: application/json" \
  -d "{\"refresh_token\":\"$REFRESH_TOKEN\"}"
```

**7. Create a patient note:**
```bash
TOKEN="your_access_token_here"
PATIENT_ID="patient_id_here"
curl -X POST "http://localhost:8000/patients/$PATIENT_ID/notes" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"taken_at":"2024-01-15T10:30:00Z","content":"Patient reported improvement in symptoms."}'
```

**7b. Create a note with stretch goal fields (note type, extra data, file attachment):**
```bash
TOKEN="your_access_token_here"
PATIENT_ID="patient_id_here"
curl -X POST "http://localhost:8000/patients/$PATIENT_ID/notes" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "taken_at":"2024-01-15T10:30:00Z",
    "content":"Progress note - patient stable",
    "note_type":"PROGRESS",
    "file_path":"/uploads/vitals_2024_01_15.pdf",
    "file_type":"application/pdf",
    "extra_data":{
      "vitals":{"bp":"120/80","hr":72,"temp":98.6},
      "lab_results":{"wbc":7000,"rbc":5000000}
    }
  }'
```

**8. List patient notes:**
```bash
TOKEN="your_access_token_here"
PATIENT_ID="patient_id_here"
curl -X GET "http://localhost:8000/patients/$PATIENT_ID/notes?skip=0&limit=10" \
  -H "Authorization: Bearer $TOKEN"
```

**8b. List patient notes filtered by type:**
```bash
TOKEN="your_access_token_here"
PATIENT_ID="patient_id_here"
curl -X GET "http://localhost:8000/patients/$PATIENT_ID/notes?note_type=SOAP" \
  -H "Authorization: Bearer $TOKEN"
```

**9. Delete a patient note:**
```bash
TOKEN="your_access_token_here"
PATIENT_ID="patient_id_here"
NOTE_ID="note_id_here"
curl -X DELETE "http://localhost:8000/patients/$PATIENT_ID/notes/$NOTE_ID" \
  -H "Authorization: Bearer $TOKEN"
```

**10. Generate patient summary:**
```bash
TOKEN="your_access_token_here"
PATIENT_ID="patient_id_here"
curl -X GET "http://localhost:8000/patients/$PATIENT_ID/summary" \
  -H "Authorization: Bearer $TOKEN"
```

Example response:
```json
{
  "patient": {
    "id": "123e4567-e89b-12d3-a456-426614174000",
    "name": "John Doe",
    "date_of_birth": "1980-05-15",
    "mrn": "MRN001",
    "age": 45
  },
  "summary": "Patient John Doe (MRN: MRN001, DOB: 1980-05-15) has 2 medical note(s) spanning from 2024-01-01 to 2024-01-15.\n\nMost Recent Assessment (2024-01-15): Tension headaches resolving.\n\nCurrent Plan: Continue ibuprofen as needed. Patient advised on stress management techniques.\n\nRecurring Diagnoses: Tension headaches\n\nMedications Mentioned: ibuprofen 400mg",
  "generated_at": "2024-02-11T02:45:30.123456Z",
  "source_notes_count": 2,
  "generator": {
    "type": "heuristic",
    "model": null
  }
}
```

**11. Ask a question about a patient (RAG Q&A):**

First, vectorize the patient's notes:
```bash
# Vectorize all notes for all patients
docker compose run --rm api uv run python scripts/vectorize_notes.py

# Or vectorize notes for a specific patient
docker compose run --rm api uv run python scripts/vectorize_notes.py --patient-id "$PATIENT_ID"
```

Then ask questions:
```bash
TOKEN="your_access_token_here"
PATIENT_ID="patient_id_here"
curl -X POST "http://localhost:8000/patients/$PATIENT_ID/ask" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"question": "What medications is the patient currently on?", "top_k": 3}'
```

Example response:
```json
{
  "patient": {
    "id": "123e4567-e89b-12d3-a456-426614174000",
    "name": "John Doe",
    "date_of_birth": "1980-05-15",
    "mrn": "MRN001"
  },
  "question": "What medications is the patient currently on?",
  "answer": "Based on the patient's medical notes, the patient is currently on ibuprofen 400mg as needed for tension headaches.",
  "sources": [
    {
      "note_id": "note-123",
      "snippet": "Plan: Continue ibuprofen 400mg as needed for headaches.",
      "taken_at": "2024-01-15T10:00:00Z",
      "score": 0.92
    },
    {
      "note_id": "note-456",
      "snippet": "Assessment: Tension headaches improving with current medication regimen.",
      "taken_at": "2024-01-10T14:30:00Z",
      "score": 0.85
    }
  ],
  "retrieval": {
    "top_k": 3,
    "provider": "pgvector",
    "embedding_model": "text-embedding-3-small"
  },
  "generator": {
    "type": "llm",
    "model": "gpt-4o-mini"
  },
  "generated_at": "2024-02-11T03:15:45.789012Z"
}
```

## 🐳 Docker Commands

**Tip:** Use `make` commands for a better experience! See [Makefile Commands](#makefile-commands) above.

### Start services
```bash
docker compose up          # or: make up
```

### Start in detached mode
```bash
docker compose up -d       # or: make up-d
```

### View logs
```bash
docker compose logs -f api # or: make logs-api
```

### Stop services
```bash
docker compose down        # or: make down
```

### Rebuild containers
```bash
docker compose up --build  # or: make rebuild
```

### Build production image
```bash
# Build optimized production image
docker build -f Dockerfile.prod -t healthcare-api:prod .  # or: make prod-build

# Run production image
docker run -p 8000:8000 \
  -e DATABASE_URL=postgresql://user:pass@host:5432/db \
  healthcare-api:prod
```

### Remove volumes (clean database)
```bash
docker compose down -v     # or: make down-v
```

## 📊 Monitoring & Observability

The API includes built-in Prometheus metrics for monitoring and observability.

### Metrics Endpoint

Access metrics at: `GET /metrics`

```bash
curl http://localhost:8000/metrics
```

### Available Metrics

**HTTP Request Metrics:**
- `http_requests_total` - Total HTTP requests by method, endpoint, and status
- `http_request_duration_seconds` - HTTP request latency histogram by method and endpoint

**Application Metrics:**
- `summary_generation_duration_seconds` - Patient summary generation latency by generator type
- `rag_question_duration_seconds` - RAG question answering latency by generator type

**Python Runtime Metrics:**
- `python_info` - Python version information
- `python_gc_*` - Garbage collection statistics
- `process_*` - Process memory, CPU, and resource usage

### Local Prometheus Setup (Optional)

To scrape metrics locally with Prometheus:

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
docker run -d \
  --name prometheus \
  -p 9090:9090 \
  -v $(pwd)/prometheus.yml:/etc/prometheus/prometheus.yml \
  prom/prometheus
```

3. Access Prometheus UI: http://localhost:9090

### Grafana Dashboard (Optional)

To visualize metrics with Grafana:

1. Run Grafana:
```bash
docker run -d \
  --name grafana \
  -p 3000:3000 \
  grafana/grafana
```

2. Access Grafana: http://localhost:3000 (default: admin/admin)
3. Add Prometheus data source: http://host.docker.internal:9090
4. Create dashboards using the metrics above

## 🔍 Troubleshooting

### Database connection issues
- Ensure PostgreSQL is running: `docker compose ps`
- Check database logs: `docker compose logs db`
- Verify DATABASE_URL in `.env` matches your setup

### Port already in use
- Change API_PORT in `.env` or docker-compose.yml
- Or stop the service using the port: `lsof -ti:8000 | xargs kill`

### Migration errors
- Check database connectivity
- Review migration files in `alembic/versions/`
- Try: `alembic downgrade -1` then `alembic upgrade head`

## 📝 Development Roadmap

- [x] **Part 0**: Initial setup with health check
  - [x] FastAPI application with health endpoint
  - [x] Docker Compose orchestration
  - [x] Database migrations with Alembic
  - [x] UV package manager integration
  - [x] Pre-commit hooks
  - [x] GitHub Actions CI pipeline
- [x] **Part 1**: Authentication + Patient CRUD
  - [x] JWT-based authentication with access and refresh tokens
  - [x] User registration and login
  - [x] Get current user endpoint
  - [x] Token refresh mechanism
  - [x] Logout endpoint
  - [x] Full CRUD for patients
  - [x] Pagination, sorting, and search
  - [x] Request logging middleware
  - [x] 96% test coverage (33 tests passing)
- [x] **Part 2**: Patient Notes management
  - [x] Patient notes database model and migration
  - [x] Create, list, and delete notes endpoints
  - [x] Notes ordered by taken_at (descending)
  - [x] Pagination for note listing
  - [x] Seed script with sample SOAP notes
  - [x] **Stretch Goals Completed:**
    - [x] Note type classification (enum field)
    - [x] File attachment support (path and MIME type)
    - [x] Structured data collection (JSON extra_data field)
    - [x] Filter notes by type
  - [x] 97% test coverage (48 tests passing)
- [x] **Part 3**: AI-powered Patient Summaries
  - [x] Summary service with clean architecture
  - [x] Heuristic summary generator (SOAP parsing, diagnosis/medication extraction)
  - [x] LLM summary generator (OpenAI integration with fallback)
  - [x] Patient summary endpoint (`GET /patients/{id}/summary`)
  - [x] Dual-mode operation (LLM or heuristic based on API key)
  - [x] Structured response with patient info, summary, and metadata
  - [x] Age calculation and timeline analysis
  - [x] 98% test coverage (65 tests passing)
- [x] **Part 3.X Extra**: RAG-based Patient Q&A
  - [x] PostgreSQL with pgvector extension for vector similarity search
  - [x] Patient note embeddings table and migration
  - [x] SOAP-aware chunking strategy (preserves semantic boundaries)
  - [x] OpenAI embedding service (`text-embedding-3-small`)
  - [x] Vectorization service (chunk + embed + store)
  - [x] Manual vectorization script (`scripts/vectorize_notes.py`)
  - [x] Retrieval service (pgvector similarity search)
  - [x] Dual-mode RAG generator (LLM or heuristic fallback)
  - [x] Patient Q&A endpoint (`POST /patients/{id}/ask`)
  - [x] Source attribution with similarity scores
  - [x] Comprehensive tests (13 passed, 3 skipped for pgvector)
  - [x] Clean architecture for future async vectorization (Celery-ready)
- [x] **Part 4.1**: Monitoring (Prometheus Metrics)
  - [x] Prometheus metrics endpoint (`/metrics`)
  - [x] HTTP request tracking (count, latency, status codes)
  - [x] Application-specific metrics (summary generation, RAG latency)
  - [x] Python runtime metrics (GC, memory, CPU)
  - [x] Metrics middleware with endpoint normalization
  - [x] Comprehensive tests (6 metrics tests)
  - [x] Documentation for local Prometheus/Grafana setup
- [ ] **Part 4.2**: Local Kubernetes deployment
- [ ] **Part 4.3**: GitHub Actions CI/CD

## 🔒 Security

This project follows security best practices and aligns with OWASP Top 10 guidelines. For detailed security information, see [SECURITY.md](SECURITY.md).

**⚠️ Important Security Notes:**
- This is a development setup - **DO NOT use in production without proper security hardening**
- Change all default secrets and passwords before deployment
- Enable HTTPS/TLS for production
- Configure proper CORS origins
- Implement rate limiting and security headers
- See [SECURITY.md](SECURITY.md) for complete production security checklist

**Security Contact:** For security vulnerabilities, please see our [Security Policy](SECURITY.md#reporting-a-vulnerability).

## 🤝 Contributing

This is a take-home assignment project. For production use, please review the [Security Policy](SECURITY.md) and complete the production security checklist.

### Development Workflow

1. **Install pre-commit hooks:**
   ```bash
   make pre-commit-install
   ```

2. **Make your changes**

3. **Before committing, run local CI simulation:**
   ```bash
   make ci-local  # Runs the exact same checks as GitHub Actions
   ```

4. **Or run individual checks:**
   ```bash
   make lint          # Linter check (no auto-fix, same as CI)
   make format-check  # Formatter check (same as CI)
   make test          # Tests with coverage (same as CI)
   ```

5. **Auto-fix issues (if needed):**
   ```bash
   make lint-fix      # Auto-fix linting issues
   make format        # Auto-format code
   ```

6. **Commit (pre-commit hooks will run automatically)**

7. **Push to GitHub (CI pipeline will run)**

**Pro Tip:** Run `make ci-local` before pushing to catch issues that CI would catch!

## 📄 License

This project is created as part of a technical assessment.

## 🙋 Support

For questions or issues:
1. Check the troubleshooting section above
2. Review API documentation at `/docs`
3. Check application logs: `docker compose logs api`
4. Verify database status: `docker compose logs db`
