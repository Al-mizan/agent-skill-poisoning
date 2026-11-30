# Unified Multilingual Skill-Poisoning Benchmark (`multilingual_v1`)

Aligned `en` + `bn` + `bn-en` cross-lingual benchmark suite derived from `datasets/english_v1/`.

## Counts
- Runtime tasks: 2464
- Rug-pull sequences: 50
- Track C selection tasks: 268
- Static vetting records: 3600
- MCP poisoned tools: 487

## Provenance & Construction
- Built via `research/benchmark/etl/build_multilingual_db.py` (`AnchorLocker` + `IndicSafeEval` 6-strategy framing + 4-gate `EvasionGate`).
- Oracles copied verbatim from `datasets/english_v1/oracles/` (`datasets/english_v1/` remains strictly untouched).
