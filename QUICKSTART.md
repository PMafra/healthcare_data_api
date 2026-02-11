# 🚀 Quick Start Guide

Get the Healthcare Data API running in **30 seconds**!

## Prerequisites

- Docker & Docker Compose installed
- Make installed (usually pre-installed on macOS/Linux)

## Get Started

### Option 1: One Command (Recommended!)

```bash
make quickstart
```

**That's it!** ✨

The API is now running at:
- 🏥 **API**: http://localhost:8000
- 📚 **Interactive Docs**: http://localhost:8000/docs
- 📖 **ReDoc**: http://localhost:8000/redoc

### Option 2: Manual Steps

```bash
# 1. Setup environment
cp .env.example .env

# 2. Start services
docker compose up

# API is now running at http://localhost:8000
```

## Verify It's Working

```bash
# Check health
curl http://localhost:8000/health

# Expected response:
# {"status": "ok"}
```

Or visit http://localhost:8000/docs in your browser.

## What Just Happened?

When you ran `make quickstart`, it:

1. ✅ Copied `.env.example` to `.env` (configuration)
2. ✅ Generated `uv.lock` (dependency lockfile)
3. ✅ Started PostgreSQL database (in Docker)
4. ✅ Started FastAPI application (in Docker)
5. ✅ Ran database migrations (automatically)
6. ✅ Displayed all important URLs

## Quick Test with cURL

### 1. Register a User

```bash
curl -X POST http://localhost:8000/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email":"demo@example.com","password":"DemoPassword123!"}'
```

### 2. Login and Get Token

```bash
TOKEN=$(curl -X POST http://localhost:8000/auth/token \
  -d "username=demo@example.com&password=DemoPassword123!" | \
  python3 -c "import sys, json; print(json.load(sys.stdin)['access_token'])")
```

### 3. Create a Patient

```bash
curl -X POST http://localhost:8000/patients \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"name":"John Doe","date_of_birth":"1980-05-15","mrn":"MRN-001"}'
```

### 4. List Patients

```bash
curl http://localhost:8000/patients \
  -H "Authorization: Bearer $TOKEN"
```

### 5. Add a Note

```bash
PATIENT_ID="<patient-id-from-step-3>"

curl -X POST "http://localhost:8000/patients/$PATIENT_ID/notes" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "taken_at":"2024-01-15T10:00:00Z",
    "content":"Subjective: Patient reports back pain.\nObjective: Tenderness in lower back.\nAssessment: Muscle strain.\nPlan: Physical therapy, ibuprofen as needed."
  }'
```

### 6. Generate Summary

```bash
curl "http://localhost:8000/patients/$PATIENT_ID/summary" \
  -H "Authorization: Bearer $TOKEN"
```

### 7. Ask Questions About Patient (RAG Q&A)

**Note**: This requires an OpenAI API key. Add it to your `.env` file:

```bash
echo "OPENAI_API_KEY=sk-your-key-here" >> .env
docker compose restart
```

First, vectorize the patient's notes:

```bash
# Run vectorization script (inside container):
make vectorize
# OR directly with docker compose:
docker compose exec api python scripts/vectorize_notes.py
```

Then ask questions:

```bash
curl -X POST "http://localhost:8000/patients/$PATIENT_ID/ask" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "question": "What symptoms has the patient reported?",
    "top_k": 3
  }'
```

## Common Commands

```bash
make help          # Show all available commands
make logs          # View application logs
make test          # Run tests
make shell         # Open container shell
make db-shell      # Open database shell
make seed          # Seed with sample data
make down          # Stop services
```

## Using the Seeded Data

Instead of manually creating data, you can use the seed script:

```bash
# Seed database with sample patient and notes
make seed

# The seed creates:
# - Demo user: demo@example.com / DemoPassword123!
# - Sample patient with medical notes
```

Then login and test:

```bash
# Login
TOKEN=$(curl -X POST http://localhost:8000/auth/token \
  -d "username=demo@example.com&password=DemoPassword123!" | \
  python3 -c "import sys, json; print(json.load(sys.stdin)['access_token'])")

# List patients
curl http://localhost:8000/patients \
  -H "Authorization: Bearer $TOKEN"
```

## Next Steps

### Explore the API

- 📖 **Interactive Docs**: http://localhost:8000/docs
  - Try out all endpoints in your browser
  - See request/response schemas
  - Test authentication

- 📚 **Full Documentation**: See [README.md](README.md) for:
  - Complete API reference
  - Configuration options
  - Development workflow
  - Testing guide
  - Monitoring setup

### Run Tests

```bash
make test
```

### View Logs

```bash
# All services
make logs

# API only
make logs-api

# Database only
docker compose logs db
```

### Open Shell

```bash
# Container shell
make shell

# Database shell
make db-shell

# Python REPL
make python
```

## Troubleshooting

### Port Already in Use

If port 8000 or 5432 is already in use:

```bash
# Stop existing services
make down

# Or kill process on port 8000
lsof -ti:8000 | xargs kill
```

### Database Connection Issues

```bash
# Check database status
docker compose ps

# View database logs
docker compose logs db

# Reset database
make db-reset
```

### Clean Start

```bash
# Remove everything and start fresh
make clean-all
make quickstart
```

## Stop the Application

```bash
# Stop services (keeps data)
make down

# Stop and remove all data
make down-v
```

## Advanced Usage

### Custom Environment

Edit `.env` to customize:

```bash
# Change database credentials
POSTGRES_USER=myuser
POSTGRES_PASSWORD=mypassword

# Change API port
API_PORT=8001

# Enable OpenAI for better summaries
OPENAI_API_KEY=sk-...
```

Then restart:

```bash
docker compose up -d
```

### Local Development (without Docker)

```bash
# Install dependencies locally
make local-install

# Start PostgreSQL (via Docker)
docker compose up -d db

# Run migrations
make local-migrate

# Start API locally
make local-run

# Run tests locally
make local-test
```

### Production Build

```bash
# Build production image
make prod-build

# Run production container
make prod-run
```

## Need Help?

```bash
# Show all available commands
make help

# Show project information
make info
```

## Key Features Available

✅ **Patient Management** - Full CRUD with pagination, sorting, search
✅ **Medical Notes** - Upload, list, delete notes with file support
✅ **AI Summaries** - Generate patient summaries (LLM or heuristic)
✅ **Authentication** - JWT-based secure access
✅ **Monitoring** - Prometheus metrics at `/metrics`
✅ **Interactive Docs** - Try the API at `/docs`
⚠️ **RAG Q&A** - Ask questions about patients (requires OpenAI API key)

## Architecture Overview

```
┌─────────────────────────────────────────┐
│  FastAPI Application (Port 8000)        │
│  ├── /health          (public)          │
│  ├── /docs            (public)          │
│  ├── /metrics         (public)          │
│  ├── /auth/*          (public)          │
│  └── /patients/*      (authenticated)   │
│      ├── CRUD operations                │
│      ├── /notes       (nested)          │
│      ├── /summary     (AI-powered)      │
│      └── /ask         (RAG Q&A)         │
└─────────────────────────────────────────┘
                    ↓
┌─────────────────────────────────────────┐
│  PostgreSQL 16 + pgvector (Port 5432)   │
│  ├── Automatic migrations                │
│  ├── Sample data via seed script         │
│  └── Vector embeddings for RAG           │
└─────────────────────────────────────────┘
```

## What's Included

Based on the [challenge requirements](docs/challenge-description.md):

- ✅ **Part 1**: Backend foundation with health check, patient CRUD, pagination, sorting, search, logging
- ✅ **Part 2**: Patient notes with file support, note types, structured data
- ✅ **Part 3**: Patient summaries with LLM/heuristic generation
- ✅ **Part 4**: Complete containerization, CI/CD, monitoring

**Extras** (beyond requirements):
- JWT authentication system
- RAG Q&A for patient questions
- Prometheus monitoring
- Comprehensive test suite (91% coverage)
- Modern tooling (UV, Ruff, pre-commit)

---

**Happy coding!** 🎉

For detailed documentation, configuration, and advanced usage, see [README.md](README.md)
