# ---- Multi-Agent Research UI ----
FROM python:3.12-slim

# Faster, cleaner Python in containers.
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUTF8=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

WORKDIR /app

# Install deps first to leverage Docker layer caching.
COPY requirements.txt .
RUN pip install -r requirements.txt

# Copy the application.
COPY . .

# Run as a non-root user.
RUN useradd -m appuser && chown -R appuser:appuser /app
USER appuser

# Railway (and most PaaS) inject a dynamic $PORT; default to 8501 locally.
ENV PORT=8501
EXPOSE 8501

# Health checking is handled by the platform via railway.json
# (healthcheckPath: /_stcore/health), so no Docker HEALTHCHECK is needed here.

# Shell form so $PORT is substituted by the platform at start.
CMD streamlit run streamlit_app.py --server.port=$PORT --server.address=0.0.0.0 --server.headless=true
