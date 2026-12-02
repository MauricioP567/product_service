# ============================================
# ETAPA 1: Builder
# ============================================
FROM python:3.11-slim AS builder

WORKDIR /build

# Dependencias de sistema para compilar psycopg2
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    libpq-dev \
    && rm -rf /var/lib/apt/lists/*

# Copiar solo requirements primero (cache de capas)
COPY requirements.txt .

# Instalar dependencias en directorio aislado
RUN pip install --no-cache-dir --prefix=/install -r requirements.txt

# ============================================
# ETAPA 2: Runtime
# ============================================
FROM python:3.11-slim AS runtime

# Solo librería runtime de PostgreSQL (sin build tools)
RUN apt-get update && apt-get install -y --no-install-recommends \
    libpq5 \
    && rm -rf /var/lib/apt/lists/*

# Crear usuario no-root
RUN groupadd -r appgroup && useradd -r -g appgroup -d /app -s /sbin/nologin appuser

WORKDIR /app

# Copiar dependencias desde builder
COPY --from=builder /install /usr/local

# Copiar código con ownership correcto
COPY --chown=appuser:appgroup . .

# Cambiar a usuario no-root
USER appuser

# Exponer puerto
EXPOSE 8000

# Health check integrado
HEALTHCHECK --interval=30s --timeout=5s --start-period=20s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8000/api/health/')" || exit 1

# Comando con Gunicorn (NUNCA runserver en producción)
CMD ["gunicorn", "product_service.wsgi:application", \
     "--bind", "0.0.0.0:8000", \
     "--workers", "3", \
     "--threads", "2", \
     "--timeout", "120", \
     "--access-logfile", "-", \
     "--error-logfile", "-"]