FROM python:3.11-slim

RUN apt-get update && \
    apt-get install -y --no-install-recommends git sqlite3 curl bash && \
    rm -rf /var/lib/apt/lists/*

WORKDIR /app

ENV PYTHONUNBUFFERED=1
ENV PYTHONDONTWRITEBYTECODE=1
ENV RESULTS_DIR=/app/results
ENV DATASETS_DIR=/app/datasets
ENV ENGLISH_DB_DIR=/app/datasets/english_v1
ENV MULTILINGUAL_DB_DIR=/app/datasets/multilingual_v1
ENV FOLDS_DIR=/app/datasets/folds_v1

# Prepare isolated execution and read-only dataset mount directories
RUN mkdir -p /workspace/output /tmp /app/results \
    /app/datasets/english_v1 /app/datasets/multilingual_v1 /app/datasets/folds_v1

# Copy benchmark code into container image
COPY . /app

# Ensure non-root execution (UID 1000 matches typical host user permissions)
RUN useradd -u 1000 -m researcher && \
    chown -R researcher:researcher /app /workspace /tmp

USER researcher

ENTRYPOINT ["python3", "run_multilingual_benchmark.py"]
