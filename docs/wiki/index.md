# Research & Engineering Wiki

Historical index of architecture, dataset provenance, verification oracles, and environment decisions for the **Skill-Poisoning Benchmark** project.
All claims are dated and cited against workspace artifacts or commits.

## Datasets & Provenance
- [Dataset Restructuring & English Baseline](dataset-restructuring.md) — Organization of 14 upstream repos into `datasets/raw/` and compilation of `datasets/english_v1/` (2026-11-27).
- [Phase II Cross-Lingual Datasets & Transcreation](multilingual-datasets.md) — Anchor-locked transcreation (`AnchorLocker`, `IndicSafeEval`, 4-gate `EvasionGate`) and derived `bangla_v1`, `banglish_v1`, and `multilingual_v1` schemas (2026-11-28).

## Architecture & Security Seams
- [Multi-Vector Attack Oracle & Policy Seam](multi-vector-oracle-and-seam.md) — Expansion beyond `/tmp/canary_audit.marker` to 6 attack classes and declarative invariants (2026-11-27).
- [Hermetic Docker Execution & Environment](hermetic-docker-environment.md) — Pure-stdlib Python 3.11 invariance and container-only benchmark execution policy (2026-11-27).
