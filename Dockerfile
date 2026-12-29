FROM python:3.13-slim

ARG MICRO=stats-progress
ENV PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    MICRO=${MICRO}

WORKDIR /app

RUN useradd --uid 10001 --create-home --shell /usr/sbin/nologin app

COPY pyproject.toml .
COPY . .

RUN pip install --upgrade pip --root-user-action=ignore && pip install --no-cache-dir --root-user-action=ignore .

USER app

EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=3s --start-period=40s --retries=3 \
  CMD python -c "import sys,urllib.request; urllib.request.urlopen(sys.argv[1], timeout=2)" \
      "http://127.0.0.1:8000/api/v1/${MICRO}/health" || exit 1

CMD ["sh", "-c", "python manage.py migrate && gunicorn --bind 0.0.0.0:8000 statsprogress.wsgi:application"]