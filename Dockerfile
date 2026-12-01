FROM apache/airflow:3.4.0-python3.12

USER root
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    libffi-dev \
    && apt-get clean \
    && rm -rf /var/lib/apt/lists/*

COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/

USER airflow

WORKDIR /opt/airflow

ENV PATH="/opt/airflow/.venv/bin:${PATH}" \
    UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    UV_PYTHON_DOWNLOADS=never

COPY --chown=airflow:root pyproject.toml uv.lock ./

# Install dependencies
RUN --mount=type=cache,target=/home/airflow/.cache/uv \
    uv sync --frozen --no-install-project

COPY --chown=airflow:root . /opt/airflow/

RUN --mount=type=cache,target=/home/airflow/.cache/uv \
    uv sync --frozen