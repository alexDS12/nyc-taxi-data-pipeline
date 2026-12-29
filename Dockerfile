FROM ghcr.io/astral-sh/uv:0.13.13 AS uv

FROM apache/airflow:slim-3.4.1-python3.12

COPY --from=uv /uv /uvx /bin/

USER airflow

WORKDIR /opt/airflow

COPY --chown=airflow:root pyproject.toml uv.lock ./

RUN uv export --frozen --no-dev --no-emit-project --format requirements.txt -o /tmp/requirements.txt \
    && uv pip install --no-cache-dir "apache-airflow[google]==${AIRFLOW_VERSION}" -r /tmp/requirements.txt \
    && rm -f /tmp/requirements.txt