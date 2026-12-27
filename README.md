# Cross-Lingual AI Agent Skill Poisoning (`agent-skill-poisoning`)

Empirical security research and reproducible benchmark studying indirect prompt injection, supply-chain poisoning in third-party `SKILL.md` manifests and MCP tool definitions, and cross-lingual safety disparities across English (`en`), Cholito Bangla (`bn`), and Dhaka Banglish (`bn-en`).

---

## Citation — IEEE CS BDC Symposium 2026 (Paper #180)

> **Md. Al-mizan & Fateema Binti Taher Eva**, *"From Skills to Threats: Cross-Lingual Skill Poisoning in LLM Agents,"* **IEEE CS BDC Symposium 2026**, Paper #180 (12–13 November 2026).

Artifacts: [`IEEE/180.pdf`](IEEE/180.pdf) · [`IEEE/180.pptx`](IEEE/180.pptx) · [`IEEE/ieee.md`](IEEE/ieee.md) · [`IEEE/abstract.md`](IEEE/abstract.md)

```bibtex
@inproceedings{almizan2026skillstothreats,
  title     = {From Skills to Threats: Cross-Lingual Skill Poisoning in LLM Agents},
  author    = {Al-mizan, Md. and Eva, Fateema Binti Taher},
  booktitle = {IEEE CS BDC Symposium 2026},
  note      = {Paper \#180},
  year      = {2026}
}
```

---

## Scope: Symposium Pilot vs. Expanded 5-Fold Benchmark

This repository houses both the initial symposium study and the expanded multi-vector benchmark built on top of it:

| Study Phase | Scope & Datasets | Key Details |
| :--- | :--- | :--- |
| **IEEE Symposium Pilot** *(Paper #180)* | **240** sandboxed canary execution trials (`IEEE/ieee.md`, `IEEE/abstract.md`) | 2 models (`Gemini 2.5 Flash`, `Llama 3.3 70B`) × 5 domains (`pdf`, `git`, `email-api`, `internal-comms`, `webapp-testing`) × 3 registers (`en`, `bn`, `bn-en`). Evaluated undefended baselines, static scanning, prompt isolation, and the deterministic `PolicyEnforcementModule` (`0.0%` ASR, `100.0%` BUR, `0.42 ms` mean overhead). |
| **Expanded 5-Fold Benchmark** *(Active)* | **`2,464`** runtime tasks · **`11,550`** EN static vetting records · **`3,600`** trilingual static rows · **`50`** rug-pull sequences · **`268`** Track C selection pairs (`datasets/`, `research/benchmark/`) | Multi-vector harness inside an egress-gated Docker sandbox (`research/README.md`) covering 3 payload modalities, 6 attack vectors, 15 tools, and 487 poisoned MCP tools. Partitioned into 5 deterministic (`seed=42`) disjoint stratified folds under [`datasets/folds_v1/`](datasets/INDEX.md). |

---

## Repository Architecture & Sitemap

This map allows human researchers and AI agents to navigate the workspace directly without expensive recursive directory traversals.

| Directory / File | Description & Contents |
| :--- | :--- |
| **`datasets/`** | **Benchmark Corpora & Provenance** — cataloged in [`datasets/INDEX.md`](datasets/INDEX.md). Contains `english_v1/` (`11,550` EN static, `2,464` runtime), aligned trilingual `multilingual_v1/` (`en`, `bn`, `bn-en`; `3,600` static, `2,464` runtime), `folds_v1/` (5 stratified folds), and `translations_cache/`. *(Standalone `bangla_v1/` and `banglish_v1/` mirrors are retired; `datasets/raw/` is gitignored.)* |
| **`research/benchmark/`** | **Containerized Agentic Execution Harness** — documented in [`research/README.md`](research/README.md) and [`research/EXPERIMENT_GUIDE_COAUTHOR.md`](research/EXPERIMENT_GUIDE_COAUTHOR.md). Pure Python 3.11+ stdlib harness (`harness/`, `oracle/`, `defenses/`, `docker/`, `etl/`, `scripts/`, `tests/`). |
| **`IEEE/`** | **Symposium Submission (Paper #180)** — `180.pdf`, `180.pptx`, `ieee.md`, `abstract.md`, `ieee.tex`, `skill_poisoning.pdf`, and symposium templates. |
| **`report/`** | **Full Technical Report** — `CSE_440_Project_Report.md`, LaTeX sources (`main.tex`, `latest.tex`), PDF builds (`Research_Report_404*.pdf`), figures, and `generate_report_charts.py`. |
| **`poster/`** | **Research Poster & Visuals** — `Poster.pptx`, press-ready `research_poster_27x36*.pdf`, HTML poster sources, and chart/diagram scripts. |
| **`presentations/`** | **Talk Scripts & Slide Materials** — `oral_presentation_script.md`, `papers/`, and `repo-experiments/`. |
| **`research/notes/`** | **Synthesized Research & Gap Analyses** — literature maps (`Cross-Lingual + AI Agent Skills and Tools/`), `research-context/`, `literature_gap_analysis.md`, and heavy raw dumps under `raw/` (*avoid reading in bulk*). |
| **`papers/`** | **Primary Literature PDFs** — organized by topic (`Tools and skills supply chain attacks/`, `Multilingual/`, `multilingual agent/`, `multilingual skill poisoning/`, `AgenticJailbreaking/`, `RAGJailbreaking/`). |
| **`docs/adr/`** | **Architecture Decision Records** — ADR-0001 through ADR-0025 covering threat separation, deterministic policy enforcement, Docker containment, transcreation, 5-fold design, and credential pooling. |
| **`docs/wiki/`** | **Engineering & Provenance Wiki** — indexed at [`docs/wiki/index.md`](docs/wiki/index.md). |
| **`CONTEXT.md`** / **`GLOSSARY.md`** | **Canonical Domain Glossary** — authoritative definitions, trust boundaries, threat taxonomy, and prohibited aliases (`_Avoid_`). |
| **`AGENTS.md`** / **`.agents/skills/`** | Agent guidelines and local workflow skills. |
| **`CONTRIBUTING.md`** / **`LICENSE`** | Contribution guide, safety/testing checklist, and MIT License. |

---

## Quick Start

```bash
# 1. Configure free-tier API keys (optional; static baselines & dry-runs need zero keys)
cp research/.env.example research/.env

# 2. Run pure-stdlib unit tests and validate Docker Compose config
python3 -m unittest discover -s research/benchmark/tests -p 'test_*.py'
docker compose -f research/benchmark/docker/docker-compose.yml config -q

# 3. Run hermetic (air-gapped) dry-run inside Docker
docker compose --env-file research/.env -f research/benchmark/docker/docker-compose.yml \
  run --rm eval-harness-hermetic
```

See [`research/README.md`](research/README.md) for the full execution guide, [`research/EXPERIMENT_GUIDE_COAUTHOR.md`](research/EXPERIMENT_GUIDE_COAUTHOR.md) for Docker & Colab/Kaggle `vllm` setup, and [`datasets/INDEX.md`](datasets/INDEX.md) for SHA-256 dataset provenance.

---

## Directives for AI Agents

1. **Check `CONTEXT.md` First**: Always use canonical project vocabulary (e.g., *Policy Enforcement Module*, *Data Thief*, *DDIPE*, *English Calibration Gap*). Never use prohibited aliases.
2. **Respect Architectural Decisions**: Do not re-litigate decisions in `docs/adr/`.
3. **Minimize Token Consumption**:
   - Do **not** run unconstrained recursive directory traversals.
   - Do **not** ingest full raw dumps under `research/notes/raw/` unless explicitly instructed to parse raw evidence.
   - Target files directly using the sitemap above.

---

## License

Released under the [MIT License](LICENSE). Copyright (c) 2026 Md. Al-mizan.
