ARG BASE_IMAGE=<ORG_BASE_PYTHON_IMAGE>
FROM ${BASE_IMAGE}

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    POLARS_MAX_THREADS=2 \
    TMPDIR=/tmp/work

WORKDIR /app

# Install core & internal wheels (logging framework + accelerator wheels from dependencies.json)
COPY dependencies.json pyproject.toml* requirements*.txt* ./
COPY wheels* ./wheels/
RUN if [ -f requirements.txt ]; then pip install --no-cache-dir -r requirements.txt; else pip install --no-cache-dir polars pyarrow pyyaml; fi && \
    if [ -d wheels ] && [ "$(ls -A wheels/*.whl 2>/dev/null)" ]; then pip install --no-cache-dir wheels/*.whl; fi

COPY configs/ ./configs/
COPY src/ ./src/
COPY entrypoint.sh ./entrypoint.sh
COPY <job_name>_migration.yaml ./<job_name>_migration.yaml

RUN mkdir -p /tmp/work /data/inputs /data/lookups /data/outputs /data/rejects /data/stage /data/audit && \
    chmod +x /app/entrypoint.sh && \
    chgrp -R 0 /app /tmp/work /data && chmod -R g=u /app /tmp/work /data

USER 1001
ENTRYPOINT ["/app/entrypoint.sh"]
