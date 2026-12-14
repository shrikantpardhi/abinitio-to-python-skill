ARG BASE_IMAGE=<ORG_BASE_PYTHON_IMAGE>
FROM ${BASE_IMAGE}

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    POLARS_MAX_THREADS=2

WORKDIR /app

COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

COPY configs/ ./configs/
COPY src/ ./src/
COPY entrypoint.sh ./entrypoint.sh
COPY <job_name>_migration.yaml ./<job_name>_migration.yaml

RUN chmod +x /app/entrypoint.sh

USER 1001
ENTRYPOINT ["/app/entrypoint.sh"]
