#!/bin/bash
# Verification script to test the Part 0 setup

set -e

echo "🔍 Verifying Part 0 Setup..."
echo ""

# Check if required files exist
echo "✓ Checking required files..."
files=(
    "pyproject.toml"
    ".env.example"
    ".gitignore"
    "Dockerfile"
    "docker-compose.yml"
    "alembic.ini"
    "README.md"
    "app/main.py"
    "app/config.py"
    "app/database.py"
    "app/routers/health.py"
    "alembic/env.py"
    "alembic/versions/20260210_initial_migration.py"
    "scripts/seed.py"
    "tests/conftest.py"
    "tests/test_health.py"
)

for file in "${files[@]}"; do
    if [ -f "$file" ]; then
        echo "  ✓ $file exists"
    else
        echo "  ✗ $file missing"
        exit 1
    fi
done

echo ""
echo "✓ All required files present!"
echo ""
echo "📦 Repository structure:"
echo ""
tree -L 2 -I '__pycache__|*.pyc|.pytest_cache' 2>/dev/null || ls -R

echo ""
echo "✅ Part 0 setup verification complete!"
echo ""
echo "Next steps:"
echo "  1. Copy .env.example to .env: cp .env.example .env"
echo "  2. Start the application: docker compose up"
echo "  3. Test health endpoint: curl http://localhost:8000/health"
echo "  4. View API docs: http://localhost:8000/docs"
