#!/bin/sh
set -e
if ! python manage.py migrate --noinput; then
  echo "WARNING: migrate failed (database temporarily unreachable); starting gunicorn anyway." >&2
fi
# gthread stays WSGI. Raise WEB_CONCURRENCY on a paid instance; keep 2 on 512 MB.
WORKERS="${WEB_CONCURRENCY:-2}"
THREADS="${GUNICORN_THREADS:-8}"
exec gunicorn config.wsgi:application \
  --config python:config.gunicorn \
  --bind "0.0.0.0:${PORT:-8000}" \
  --worker-class gthread \
  --workers "$WORKERS" \
  --threads "$THREADS" \
  --timeout 30 \
  --keep-alive 5 \
  --max-requests 1000 \
  --max-requests-jitter 50 \
  --access-logfile - \
  --error-logfile -
