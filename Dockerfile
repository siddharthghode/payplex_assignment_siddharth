FROM python:3.14-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PORT=8000 \
    APP_NAME="DevOpsAssignment_siddharth" \
    APP_ENV="production" \
    APP_VERSION="1.0.0" \
    DEBUG="False" \
    ALLOWED_HOSTS="*"

WORKDIR /app

# create group and user 
RUN groupadd --gid 10001 appgroup && \
    useradd --uid 10001 --gid appgroup --no-create-home --shell /usr/sbin/nologin appuser

# Install dependencies 
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy only application source files
COPY --chown=10001:10001 manage.py .
COPY --chown=10001:10001 config/ ./config/
COPY --chown=10001:10001 api/ ./api/

USER 10001:10001

EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
    CMD python -c "import os, urllib.request; port = os.environ.get('PORT', '8000'); urllib.request.urlopen(f'http://127.0.0.1:{port}/health', timeout=3)" || exit 1

CMD ["sh", "-c", "exec gunicorn config.wsgi:application --bind 0.0.0.0:${PORT} --workers 2 --access-logfile - --error-logfile -"]
