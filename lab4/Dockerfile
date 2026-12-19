FROM python:3.13-slim

WORKDIR /app

RUN pip install --no-cache-dir Flask psycopg2-binary redis requests

COPY access.py ./
COPY auth ./auth
COPY auth_service ./auth_service
COPY database ./database
COPY lab4 ./lab4

CMD ["python", "-m", "lab4.app"]
