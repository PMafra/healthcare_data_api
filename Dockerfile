# Use Python 3.13 slim image
FROM python:3.13-slim

# Set environment variables
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    postgresql-client \
    && rm -rf /var/lib/apt/lists/*

# Install uv using the official installer
# https://docs.astral.sh/uv/guides/integration/docker/
COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/

# Set working directory
WORKDIR /app

# Copy dependency files first for better layer caching
# This enables Docker to cache the dependency layer
COPY pyproject.toml uv.lock* ./

# Install dependencies using uv sync (including dev dependencies for testing)
# --frozen ensures we use the exact versions from uv.lock
# --no-install-project skips installing the project itself (just dependencies)
# --dev includes development dependencies (pytest, ruff, etc.)
RUN --mount=type=cache,target=/root/.cache/uv \
    uv sync --frozen --no-install-project --dev

# Copy application code
COPY . .

# Install the project itself in editable mode for development
RUN --mount=type=cache,target=/root/.cache/uv \
    uv sync --frozen --dev

# Expose port
EXPOSE 8000

# Run the application using uv run
CMD ["uv", "run", "uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--reload"]
