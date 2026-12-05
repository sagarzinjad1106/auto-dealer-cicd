# Stage 1: Builder stage
FROM python:3.11-slim AS builder

WORKDIR /build

COPY app/requirements.txt .
RUN pip wheel --no-cache-dir --default-timeout=100 --wheel-dir /build/wheels -r requirements.txt

# Stage 2: Final lightweight production image
FROM python:3.11-slim

WORKDIR /app

# Copy compiled wheels from builder and install locally without internet
COPY --from=builder /build/wheels /wheels
RUN pip install --no-cache-dir --no-index --find-links=/wheels /wheels/*

# Copy application code
COPY app/ /app/

# Create a non-root user for security
RUN useradd -m appuser
USER appuser

EXPOSE 5000

# Run with Gunicorn production server
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "main:app"]

