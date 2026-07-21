FROM python:3.13-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

RUN apt-get update \
    && apt-get install --yes --no-install-recommends tini \
    && rm -rf /var/lib/apt/lists/* \
    && useradd --create-home --uid 10001 --shell /usr/sbin/nologin appuser

COPY pyproject.toml ./
COPY src ./src
RUN pip install --no-cache-dir .

USER appuser

ENTRYPOINT ["/usr/bin/tini", "-g", "--"]
CMD ["sh", "-c", "uvicorn walmart_demo.app:app --host 0.0.0.0 --port ${PORT:-8080} --no-access-log"]
