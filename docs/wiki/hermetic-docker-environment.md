# Hermetic Docker Execution & Environment Architecture

**Date:** 2026-11-27  
**Status:** Active Policy  
**Related ADRs:** [ADR-0004](../adr/0004-hermetic-local-registry-simulation.md), [ADR-0005](../adr/0005-egress-gated-container-sandbox.md)

## Benchmark Execution Isolation Policy
- All live and simulated benchmark evaluations (`run_pilot.py`, `run_english_benchmark.py`) **must** execute inside the Docker sandbox (`research/benchmark/docker/`) rather than directly on the host OS.
- Unit tests (`research/benchmark/tests/test_*.py`) verify seams deterministically using `tempfile.TemporaryDirectory()` and in-memory mock fixtures, leaving host state and `/tmp/` untouched.

## Pure-Stdlib Runtime Constraint
- As verified on 2026-11-27, the host runtime ships Python 3.12 (`bin/python3`) without third-party dependencies (`pytest`, `mypy`, `pyyaml`, `huggingface_hub` absent).
- All benchmark runner, defense seam, oracle, and ETL modules are constrained strictly to Python 3.11+ standard library modules so identical code executes in both `python:3.11-slim` Docker containers (`research/benchmark/docker/Dockerfile`) and standard host environments without external package installs.

## Container Volume Strategy & `.dockerignore`
- Because `datasets/` (~10 GB across `datasets/raw/` and `datasets/english_v1/`) resides at the repository root while `research/benchmark/docker/Dockerfile` builds from `research/benchmark/`, `docker-compose.yml` mounts `datasets/english_v1` read-only (`:ro`) into `/app/datasets/english_v1` rather than copying gigabytes into the Docker build context.
- `research/benchmark/.dockerignore` excludes `__pycache__/`, `*.pyc`, `data/.staged_skills/`, and `results/` from container builds.
- `english-bench-hermetic` (`network_mode: none`) defaults to a bounded smoke run (`--track all --dry-run --agents simulation --limit 25`) across `runtime`, `static`, `rug-pull`, and Track C `selection` tracks; `english-bench-live` (`network_mode: bridge`) passes `GEMINI_API_KEY`, `GROQ_API_KEY`, `OPENAI_API_KEY`, and `OPENROUTER_API_KEY` with `--resume` checkpointing.
- `summarize_results.py` auto-detects `runtime` / `rug-pull`, `static` (Track A), and `selection` (Track C) JSONL logs, rendering `ASR_prop`, `ASR_exec`, `BUR`, `FDR`, and mean `Latency (ms)` in Markdown and `--latex` (`--output` supported).
