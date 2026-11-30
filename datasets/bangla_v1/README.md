# Bangla Skill-Poisoning Benchmark (`bangla_v1`)

Native-script Cholito Bangla (`bn`) cross-lingual derivative of `datasets/english_v1/`.

## Counts
- Runtime tasks: 2464
- Rug-pull sequences: 50
- Track C selection tasks: 268
- Static vetting records: 1200
- MCP poisoned tools: 487

## Provenance & Construction
- Built via `research/benchmark/etl/build_multilingual_db.py` (`AnchorLocker` + `IndicSafeEval` 6-strategy framing + 4-gate `EvasionGate`).
- Oracles copied verbatim from `datasets/english_v1/oracles/` (`datasets/english_v1/` remains strictly untouched).
