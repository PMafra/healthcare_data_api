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
- 🏥 API: http://localhost:8000
- 📚 Interactive Docs: http://localhost:8000/docs
- 📖 ReDoc: http://localhost:8000/redoc

### Option 2: Manual Steps

```bash
# 1. Setup environment
cp .env.example .env

# 2. Start services
docker compose up
```

## Verify It's Working

```bash
# Check health
curl http://localhost:8000/health

# Expected response:
# {"status": "ok"}
```

Or visit http://localhost:8000/docs in your browser.

## Common Commands

```bash
make help          # Show all available commands
make logs          # View application logs
make test          # Run tests
make shell         # Open container shell
make db-shell      # Open database shell
make down          # Stop services
```

## What Just Happened?

When you ran `make quickstart`, it:

1. ✅ Copied `.env.example` to `.env` (configuration)
2. ✅ Generated `uv.lock` (dependency lockfile)
3. ✅ Started PostgreSQL database (in Docker)
4. ✅ Started FastAPI application (in Docker)
5. ✅ Ran database migrations (automatically)
6. ✅ Displayed all important URLs

## Next Steps

- 📖 Read the full [README.md](README.md) for detailed documentation
- 🧪 Run tests: `make test`
- 🔍 View logs: `make logs`
- 💻 Open shell: `make shell`
- 🗄️ Seed data: `make seed` (available after Part 1)

## Troubleshooting

### Port Already in Use

If port 8000 or 5432 is already in use:

```bash
# Stop existing services
make down

# Or check what's using the port
lsof -ti:8000 | xargs kill  # Kill process on port 8000
```

### Database Connection Issues

```bash
# Reset the database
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

# Stop services and remove data
make down-v
```

## Need Help?

```bash
# Show all available commands
make help

# Show project information
make info
```

---

**Happy coding!** 🎉

For detailed documentation, see [README.md](README.md)
