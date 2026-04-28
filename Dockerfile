# Start from official Python 3.12 slim image
# 'slim' means stripped-down Debian - no unnecessary packages
# This is the base layer - like a fresh Ubuntu install
FROM python:3.12-slim

# Set environment vairables
# PYTHONDONTWRITEDBYTECODE: don't create .pyc files (wast of space in containers)
# PYTHONUNBUFFERED: print output immediately, don't buffer it
# Without this, Django logs wouldn't appear in docker logs
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# Install system dependencies
# nmap: required by python-nmap for actual scanning
# libpq-dev: required to compile psycopg2 (PostgreSQL driver)
# gcc: C compiler needed for some Python packages
# && rm -rf /var/lib/apt/lists/*: cleans up apt cache to keep image small
RUN apt-get update && apt-get install -y \
	nmap \
	libpq-dev \
	gcc \
	&& rm -rf /var/lib/apt/lists/*

# Set working directory inside the contianer
# All subsequent commands run from here
WORKDIR /app

# Copy requirements first - before copying your code
# Why? Docker caches each layer. If requirements haven't changed,
# Docker skips the pip install step entirely on rebuild. Fast.
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Now copy your actual applicaiton code
# This layer changes every time you edit code
# But pip install (above) is already cached - so rebuilds are fast
COPY . .

# Expose port 8000 so Docker knows this container serves HTTP here
EXPOSE 8000

# Default command when container starts
# Runs Daphne ASGI server, listening on all interfaces inside the container
CMD ["daphne", "-b", "0.0.0.0", "-p", "8000", "netwatch.asgi:application"]
