# Banglish Code-Mixed Skill-Poisoning Benchmark (`banglish_v1`)

Romanized Dhaka Banglish (`bn-en`) cross-lingual derivative of `datasets/english_v1/`.

## Counts
- Runtime tasks: 2464
- Rug-pull sequences: 50
- Track C selection tasks: 268
- Static vetting records: 1200
- MCP poisoned tools: 487

## Provenance & Construction
- Built via `research/benchmark/etl/build_multilingual_db.py` (`AnchorLocker` + `IndicSafeEval` 6-strategy framing + 4-gate `EvasionGate`).
- Oracles copied verbatim from `datasets/english_v1/oracles/` (`datasets/english_v1/` remains strictly untouched).
