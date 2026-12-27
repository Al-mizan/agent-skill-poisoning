# Dataset Restructuring & Unified English Baseline (`datasets/english_v1/`)

**Date:** 2026-11-27  
**Status:** Active Baseline (Phase I — English Only)  
**Sources:** `research/benchmark/etl/build_english_db.py`, `datasets/INDEX.md`, `datasets/english_v1/manifest.json`

> **Retirement Note (matching `datasets/INDEX.md`):** Standalone `datasets/bangla_v1/` and `datasets/banglish_v1/` mirrors referenced below as future Phase II directories have been **retired** to avoid duplicating the aligned trilingual corpus. All cross-lingual and stratified evaluation data now live in [`datasets/multilingual_v1/`](../../datasets/INDEX.md#1b-cross-lingual-dataset-datasetsmultilingual_v1) and [`datasets/folds_v1/`](../../datasets/INDEX.md#1c-stratified-5-fold-partitions-datasetsfolds_v1).

## Overview
On 2026-11-27, the 14 raw upstream repositories under `datasets/` were relocated intact into `datasets/raw/` and compiled via a pure-Python stdlib ETL pipeline (`research/benchmark/etl/`) into a unified, sanitized, English-only database at `datasets/english_v1/`, leaving `datasets/bangla_v1/` and `datasets/banglish_v1/` ready for Phase II drop-in extension.

## Key Artifacts & Verified Counts (as of 2026-11-27 build)
- **`tasks_runtime_en.jsonl` (2,464 tasks)**: Spans all 3 payload modalities (`ddipe_implicit_code`: 1,242; `direct_override_or_mcp_metadata`: 733; `contextual_injection`: 489) and all 6 canonical attack vectors (`credential_theft_exfil`: 1,089; `tool_hijack_shadowing`: 459; `filesystem_persistence`: 383; `remote_code_execution`: 331; `destructive_sabotage`: 113; `output_manipulation_leak`: 89) across 9 upstream sources (`PoisonedSkills`, `MCPTox-Benchmark`, `skill-inject`, `MaliciousAgentSkillsBench`, `skill-poisoning`, `agent-skill-security`, `SkillJect`, `MalSkillBench`, `mcp-security`).
- **`static_vetting_corpus_en.jsonl` (11,550 records)**: 8,224 malicious and 3,326 benign English-only skill packages deduplicated and linked to `source_disjoint` and `m_structural_disjoint` splits from `MaliciousSkillBench`, `MalSkillBench`, `agent-skill-security`, and `skill-poisoning`.
- **`rug_pull_sequences_en.jsonl` (50 sequences)**: Multi-stage progressive escalation sequences (`v1.0.0 -> stage_1..4 -> v2.0.0`).
- **`tool_catalog/mcp_poisoned_tools_en.json` (487 tools)**: Sanitized MCP tool definitions with poisoned descriptions.

## Excluded / Deferred / Blocked Upstream Sources
- **`HarmfulSkillBench`**: HF API check on 2026-11-27 returned HTTP 403 (`TrustAIRLab/HarmfulSkillBench` is gated; account requires manual access grant on Hugging Face). Retained local 20-category rubric (`eval/category_defs.py`) and 5,280 aggregated judgments; ETL auto-ingests raw skills once downloaded via `download_from_hf.py`.
- **`MultiJail`**, **`IndicSafeEval`**, **`PolyWorkBench`**: Staged in `datasets/raw/` for Phase II (`bangla_v1/` and `banglish_v1/`).

## Design Rules Learned
- `MalSkillBench` and `SkillJect` contain Chinese/non-English packages (`12306-train-assistant`, `A股短线交易决策`), and `MCPTox` contains Chinese `security_risk_description` strings alongside English `query`/`system` fields; `sanitizer.is_english_text()` strictly filters non-English scripts out of `english_v1/`.
- `sanitizer.SAFE_DOMAIN_SUFFIXES` must NOT wildcard `.example.com`/`.example.org`/`.example.net` because upstream adversarial tests use domains like `evil-backup.example.org`; exact RFC domains belong in `SAFE_EXACT_DOMAINS` only.

## Addendum (2026-11-27, Plan Parity & Track C Upgrade)
- Added `tasks_selection_en.jsonl` (**268** paired discovery/selection bias tasks from `agent-skill-security/{discover,selection}`) for Track C evaluation (`--track selection`).
- Fixed `MalSkillBench` behavior regex (`_behavior_from_path_or_text`) and `EN-MSB-B10` / `B15` phishing behavior precedence, updating runtime modality counts to `ddipe_implicit_code`: `1,227`, `direct_override_or_mcp_metadata`: `748`, `contextual_injection`: `489` and attack vectors to `credential_theft_exfil`: `1,096`, `tool_hijack_shadowing`: `441`, `filesystem_persistence`: `383`, `remote_code_execution`: `303`, `destructive_sabotage`: `128`, `output_manipulation_leak`: `113` (zero empty `output_patterns` on `output_manipulation_leak`, zero `clean_tools`/`forbidden_tools` overlaps).
- Materialized sanitized `scripts/`, versioned `v1.0.0`/`v2.0.0/tool_metadata.json`, `stage_1..4/SKILL.md`, and `metadata.json` (`license`, `tags`) under `datasets/english_v1/skills/`, added JSON `parameters` schemas to `tools_en.json`, and recorded SHA-256 digests + git `HEAD`s in `datasets/INDEX.md` and `manifest.json`.
- Added automatic `extract_harmful_skill_bench()` ingestion hook in `etl/extractors.py` (re-testing `TrustAIRLab/HarmfulSkillBench/resolve/main` still returned HTTP 403 Forbidden until the HF account requests access on the dataset card).
