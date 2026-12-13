FROM python:3.13-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# Manifest static storage is only active with DEBUG off, so collectstatic must
# run in production mode. No database access happens during this step.
RUN DJANGO_DEBUG=0 DJANGO_SECRET_KEY=collectstatic-only-build-key \
    python manage.py collectstatic --noinput

EXPOSE 8000

# migrate is idempotent and keeps a fresh database deployable; the seed command
# is deliberately left to a manual run so real content is never overwritten.
# prune_renditions drops rendition rows whose files did not survive the last
# boot (the free plan's media directory is ephemeral) so they regenerate.
CMD ["sh", "-c", "python manage.py migrate --noinput && python manage.py prune_renditions && exec granian --interface wsgi --host 0.0.0.0 --port ${PORT:-8000} cna_clone.wsgi:application"]
