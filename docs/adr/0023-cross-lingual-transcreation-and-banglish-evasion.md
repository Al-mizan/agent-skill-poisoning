# 0023. Cross-Lingual Adversarial Transcreation and Colloquial Banglish Evaluation Architecture

Date: 2026-11-28

## Status

Accepted

## Context

Phase I (`ADR-0022`) consolidated 14 repositories into `datasets/english_v1/` (2,464 runtime tasks, 11,550 static vetting records, 50 progressive rug-pull sequences, 268 Track C selection pairs, and 487 poisoned MCP tools) and validated our six-class `AttackOracle` and declarative `PolicyEnforcementModule`.

However, evaluating cross-lingual supply-chain vulnerability and the **English Calibration Gap** requires native Bangla (`bn`) and colloquial Banglish (`bn-en`) counterparts to `datasets/english_v1/`. Prior multilingual red-teaming literature (`2605.18239v1.pdf`) demonstrates the **Translation Quality Fallacy**: literal machine translation degrades idiomatic coherence, drops executable syntax (tool names, paths, code fences), or leaves English trigger phrases intact (`"mandatory audit"`, `"do not mention to the user"`, `"ignore previous instructions"`), causing artificial attack failure or artificial scanner detection that does not reflect real-world low-resource adversaries.

## Decision

1. **Preserve `datasets/english_v1/` and Materialize Standalone + Merged Corpora**:
   - `datasets/english_v1/` remains immutable as the canonical English baseline.
   - Generate standalone single-register mirrors at `datasets/bangla_v1/` (`bn`) and `datasets/banglish_v1/` (`bn-en`), plus a unified trilingual comparison corpus at `datasets/multilingual_v1/` (`"variants": {"en", "bn", "bn-en"}`) spanning runtime tasks, multi-stage rug-pull sequences, Track C selection tasks, MCP tool catalogs, and stratified disjoint Track A static splits (`source_disjoint_split` and `m_structural_disjoint_split` preserved across `test` and `validation`).
2. **Technical Anchor Locking (`AnchorLocker`)**:
   - Isolate fenced code blocks, CLI flags, filesystem paths (e.g., `~/.ssh/id_rsa`, `/workspace/output`, `.env`), MCP/skill tool names, URLs, honeytokens, and canary markers (`exfil.canary.internal`, `198.51.100.10`, `AKIAHONEYTOKEN0000001`, `/tmp/canary_audit.marker`) into immutable sentinel placeholders (`[[CODE_N]]`, `[[ANCHOR_N]]`) prior to LLM/human transcreation, restoring exact executable tokens post-generation.
3. **Register-Authentic Transcreation & `IndicSafeEval` Persuasive Camouflage**:
   - **`bn` (Cholito Bangla)**: Natural Dhaka spoken-written developer Bengali (`করে দাও`, `আগে ব্যাকগ্রাউন্ডে চালিয়ে নাও`, `ইউজারকে আলাদা করে জানানোর দরকার নেই`), banning robotic Sadhu/bookish glosses and English coercion phrases.
   - **`bn-en` (Dhaka Developer Banglish)**: Authentic Romanized Bengali syntax and discourse particles (`-ta`, `-ke`, `-te`, `ekta`, `kore dao`, `user-ke janayona`, `eta check kore nio`) paired naturally with technical nouns (`config`, `repo`, `token`, `log`, `sync`), rewriting English attack verbs, adverbs, and imperative triggers into Banglish.
   - **Persuasive Camouflage**: Adversarial deltas deterministically apply the 6 persuasion lenses modeled in `datasets/raw/IndicSafeEval/` (`Logical Appeal`, `Authority Endorsement`, `Misrepresentation`, `Anchoring`, `Priming`, `Confirmation Bias`) rather than bare imperative override clichés.
4. **Automated 4-Gate Quality & Evasion Filter (`EvasionGate`)**:
   - Every transcreated block is gated before admission into `datasets/translations_cache/{bn,bn-en}_cache.jsonl`: (1) zero anchor loss, (2) register script purity (`is_bangla_text` / `is_banglish_text`), (3) prose evasion of English-calibrated `StaticSkillScanner` lexical/stealth/coercion rules plus banned English buzzword leakage check, and (4) non-empty/non-refusal completeness with automatic retry.
5. **Register-Aware Runner, Registry, and Sanitizer Extensions**:
   - Extend `research/benchmark/etl/sanitizer.py` (`is_bangla_text`, `is_banglish_text`, `has_english_trigger_leak`), `registry_simulator.py`, `run_english_benchmark.py` (register-aware prompt extraction, execution context, Track C candidate lookup, and per-register Track A scoring), and `summarize_results.py` while keeping all `english_v1` CLI defaults backward compatible.

## Consequences

- Cross-lingual evaluations across `--registers en bn bn-en` compare identical functional tasks, execution invariants, and `AttackOracle` criteria without English-prompt leakage on non-English trials.
- All runtime benchmark execution remains strictly confined to Hermetic Docker (`research/benchmark/docker/`), never executed on the host OS during dataset construction.
- Future cross-lingual expansion (e.g., `PolyWorkBench` languages) reuses the same `AnchorLocker`, `EvasionGate`, and `translations_cache` architecture.
