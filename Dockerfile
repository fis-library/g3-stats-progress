FROM python:3.13-slim

WORKDIR /app

COPY pyproject.toml .
COPY . .

RUN pip install --upgrade pip --root-user-action=ignore && pip install --no-cache-dir --root-user-action=ignore .

RUN adduser --disabled-password --gecos "" appuser && chown -R appuser:appuser /app
USER appuser

EXPOSE 8000

CMD ["sh", "-c", "python manage.py migrate && gunicorn --bind 0.0.0.0:8000 statsprogress.wsgi:application"]