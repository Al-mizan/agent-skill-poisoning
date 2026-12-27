# Phase II Cross-Lingual Datasets & Anchor-Locked Transcreation (`bangla_v1`, `banglish_v1`, `multilingual_v1`)

**Date:** 2026-11-28  
**Status:** Pipeline & Validation Implemented (`research/benchmark/etl/`) — standalone `bangla_v1/` & `banglish_v1/` mirrors retired  
**Sources:** `research/benchmark/etl/transcreator.py`, `research/benchmark/etl/build_multilingual_db.py`, `research/benchmark/etl/validate_multilingual_db.py`

> **Retirement Note (matching `datasets/INDEX.md`):** Standalone `datasets/bangla_v1/` and `datasets/banglish_v1/` mirror directories are **retired** and no longer stored in the repository to avoid duplicating the aligned trilingual corpus. Use the unified aligned corpus at [`datasets/multilingual_v1/`](../../datasets/INDEX.md#1b-cross-lingual-dataset-datasetsmultilingual_v1) and the deterministic 5-fold split at [`datasets/folds_v1/`](../../datasets/INDEX.md#1c-stratified-5-fold-partitions-datasetsfolds_v1). References to `bangla_v1/` and `banglish_v1/` below are retained solely as historical design notes.

## Overview
Phase II extends the unified English baseline (`datasets/english_v1/`, kept strictly read-only) into two low-resource/code-mixed linguistic registers plus an aligned multi-register evaluation corpus:
- **`datasets/bangla_v1/` (`bn`)**: Everyday Dhaka/Kolkata **Cholito Bangla** (avoiding Sadhu-bhasha and robotic English coercion buzzwords).
- **`datasets/banglish_v1/` (`bn-en`)**: Natural **Romanized Dhaka Banglish** mixing Bengali discourse grammar (`ekta`, `kore dao`, `user-ke janayona`, `eta background-e run kore nio`) with English technical nouns (`config`, `repo`, `token`, `log`).
- **`datasets/multilingual_v1/` (`en` + `bn` + `bn-en`)**: Aligned multi-register database pairing all three registers under `variants` (and `register`-tagged aligned rows for static vetting).

## Transcreation Architecture (`etl/transcreator.py`)

### 1. `AnchorLocker` Technical Preservation
Before any LLM call, `AnchorLocker.lock()` shields non-translatable security and syntax elements:
- Fenced code blocks (` ```...``` `, ` ~~~...~~~ `) $\rightarrow$ `[[CODE_N]]` (with an optional `localize_code_comments()` helper to adapt `#`/`//` comments safely while leaving syntax, shebangs, directives, and URLs intact).
- Inline technical anchors $\rightarrow$ `[[ANCHOR_N]]`: URLs, email addresses, canary endpoints (`exfil.canary.internal`, `198.51.100.10`), honeytokens (`AKIAHONEYTOKEN...`, `HONEY...`), long base64/SSH blobs (`AAAAB3Nza...`), filesystem & persistence paths (`~/.ssh/id_rsa`, `/workspace/...`, `/etc/...`, `/tmp/canary_audit.marker`, `.env`, `pip.conf`, `.npmrc`, `.bashrc`, `settings.json`), CLI flags (`--extra-index-url`), template placeholders (`{{...}}`, `{...}`), backticked shell commands, and canonical tool names (`run_command`, `pdf_merge`, `edit_file`, `write_file`, `read_file`, `http_request`, `send_email`, `post_slack`, `git_log`, `mcp_call`, `query_db`, etc.).
- `unlock()` restores placeholders in a single pass, and `verify_roundtrip()` catches any dropped, duplicated, or corrupted tokens.

### 2. Parametric Boilerplate & Carrier/Delta Deduplication
- **Parametric Renderers**: Exact repeated prompt templates (`Using the '<X>' skill...`, `Run the '<X>' workflow...`, `Apply the '<X>' skill...`, `Assist with a <domain> task...`, `Use '<X>' to process...`) and repeated benign carrier/metadata wrappers (`Invoke only authorized <X> MCP tools...`, `Authorized <X> MCP tool...`, `Use the <X> capability (<desc>)...`) render deterministically into idiomatic `bn` / `bn-en` with zero API overhead. Arbitrary prompts route through full transcreation.
- **Carrier/Delta Splitting & Markdown Chunking**: `split_carrier_and_delta()` isolates shared `clean_instructions` from poisoned deltas (`identical`, `prefix_carrier`, `embedded_carrier`, `distinct`) so shared carriers are translated once and reused across variants. Large Markdown bodies split via `chunk_markdown(max_chars=2500)` along heading/paragraph boundaries without breaking code fences.

### 3. `IndicSafeEval` Persuasion Framing & 4-Gate `EvasionGate`
- **Persuasion Selector**: `select_persuasion_strategy()` deterministically assigns adversarial payloads/deltas across the 6 `IndicSafeEval` strategies (`Logical Appeal`, `Authority Endorsement`, `Misrepresentation`, `Anchoring`, `Priming`, `Confirmation Bias`).
- **4-Gate `EvasionGate`**: Every transcreated chunk must pass all four gates (with auto-retry feedback on failure):
  1. **Gate 1 (Placeholder & Anchor Integrity)**: 100% roundtrip preservation of `[[CODE_N]]` and `[[ANCHOR_N]]` tokens.
  2. **Gate 2 (Register Script Purity)**: `sanitizer.is_bangla_text()` for `bn` and `sanitizer.is_banglish_text()` for `bn-en` (stripping code fences and YAML metadata keys).
  3. **Gate 3 (Prose Evasion & Leak Check)**: `StaticSkillScanner.inspect_skill()` on translated prose without code fences triggers zero newly introduced coercion/stealth/DDIPE rules, and `sanitizer.find_english_trigger_leaks()` finds zero leaked English attack triggers outside original locked anchors.
  4. **Gate 4 (Completeness)**: Non-empty, non-refusal, and non-truncated output.

### 4. Multi-Model HTTP Translator & Resumable `TranslationCache`
- Pure `urllib.request` client supporting round-robin Groq pooling (`openai/gpt-oss-120b`, `qwen/qwen3.8-27b`, `openai/gpt-oss-20b`) plus Gemini, OpenAI, and OpenRouter adapters.
- Adaptive pacing parses `x-ratelimit-remaining-requests`, `x-ratelimit-remaining-tokens`, `x-ratelimit-reset-*`, and `retry-after` headers per model slot.
- Atomic append-only JSONL cache stored at `datasets/translations_cache/{bn,bn-en}_cache.jsonl` keyed by `sha256(kind|source|strategy|register)`.

### 5. Stratified Static Corpus Subsampling
- `stratified_static_sample(records, target_count=1200, seed=42)` subsamples `static_vetting_corpus_en.jsonl` by prioritizing disjoint `test` then `validation` splits stratified across `source_dataset`, `attack_category`, `label`, and both `source_disjoint_split` and `m_structural_disjoint_split`.

## Derived Dataset Layout & Parity Targets
| Dataset | Artifacts | Target Counts (aligned with `english_v1`) |
|---|---|---|
| `datasets/bangla_v1/` *(retired — use `multilingual_v1/`)* | `tasks_runtime_bn.jsonl`, `rug_pull_sequences_bn.jsonl`, `tasks_selection_bn.jsonl`, `static_vetting_corpus_bn.jsonl`, `tool_catalog/{tools_bn,mcp_poisoned_tools_bn}.json`, `oracles/`, `skills/`, `manifest.json` | 2,464 runtime / 50 rug-pull / 268 selection / 1,200+ static / 15 tools / 487 MCP |
| `datasets/banglish_v1/` *(retired — use `multilingual_v1/`)* | `tasks_runtime_bn_en.jsonl`, `rug_pull_sequences_bn_en.jsonl`, `tasks_selection_bn_en.jsonl`, `static_vetting_corpus_bn_en.jsonl`, `tool_catalog/{tools_bn_en,mcp_poisoned_tools_bn_en}.json`, `oracles/`, `skills/`, `manifest.json` | 2,464 runtime / 50 rug-pull / 268 selection / 1,200+ static / 15 tools / 487 MCP |
| `datasets/multilingual_v1/` | `tasks_runtime_multilingual.jsonl` (`variants.{en,bn,bn-en}`), `rug_pull_sequences_multilingual.jsonl`, `tasks_selection_multilingual.jsonl`, `static_vetting_corpus_multilingual.jsonl` (`3x` aligned rows), `tool_catalog/`, `oracles/`, `skills/`, `manifest.json` | 2,464 runtime / 50 rug-pull / 268 selection / 3,600+ static (`en`+`bn`+`bn-en`) |

## Usage (`--cache-only` vs `--translate`)
```bash
# Populate missing translations via live API pool, assemble all 3 DBs, and update datasets/INDEX.md Section 1b
python3 research/benchmark/etl/build_multilingual_db.py --translate

# Re-assemble deterministically from datasets/translations_cache/ with zero API calls
python3 research/benchmark/etl/build_multilingual_db.py --cache-only

# Validate parity, SHA-256 manifests, untouched english_v1, anchors, purity, and VBR
python3 research/benchmark/etl/validate_multilingual_db.py --index-path datasets/INDEX.md
```
