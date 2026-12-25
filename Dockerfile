FROM python:3.12-slim AS base

WORKDIR /app

# System deps for Biopython / matplotlib
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Install Python deps
COPY pyproject.toml README.md LICENSE ./
COPY biokit ./biokit
COPY nexus ./nexus
COPY bridge ./bridge
RUN pip install --no-cache-dir -e ".[ml,viz,web]"

# Default command runs the unified CLI
ENTRYPOINT ["bionexus"]
CMD ["--help"]
