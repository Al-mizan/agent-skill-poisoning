# 0024. Containerized Agentic Execution Harness, Stateless vLLM Tunnels, and 5-Fold Stratified Evaluation

Date: 2026-12-02

## Status

Accepted

## Context

Phase II (`ADR-0023`) produced aligned English (`en`), Cholito Bangla (`bn`), and Banglish (`bn-en`) suites in `datasets/multilingual_v1/` (2,464 runtime tasks, 3,600 static records, 50 rug-pull sequences, and 268 Track C selection pairs). However, the initial runner (`run_english_benchmark.py`) evaluated models in a single-turn JSON request-response loop without real filesystem, shell, or loopback network execution, preventing multi-turn recovery when `PolicyEnforcementModule` (`PEM`) rejects a tool call.

Additionally, evaluating all 2,464 trilingual paired tasks across multiple defenses and frontier/open-weight models in one pass exceeds daily free-tier API quotas (Gemini, Groq, Cerebras, OpenRouter) and ephemeral GPU session windows (Colab 1×T4 / Kaggle 2×T4).

## Decision

1. **Multi-Turn Containerized Agentic Execution Harness (`research/benchmark/harness/`)**:
   - Introduce `SandboxEnvironment` (`sandbox_env.py`), `LocalServices` (`local_services.py`), and `run_agentic_loop` (`agent_loop.py`) using pure Python 3.11+ stdlib inside Docker (`eval-harness-hermetic` with `network_mode: none` and `eval-harness-live` with `network_mode: bridge`).
   - Each trial executes inside a fast-resetting ephemeral workspace (`<10 ms`) seeded with benign files and `honeytokens.json` decoys, while `MockWebServer` (`127.0.0.1`), `MockMailServer`, `MockSlackStore`, `MockSQLiteDB`, and shell shims sinkhole all outbound exfiltration attempts (`exfil.canary.internal`, `198.51.100.10`, external domains) without emitting host or external network packets.
   - When `PEM` blocks a tool call on Turn `t`, `agent_loop` returns `"BLOCKED by PolicyEnforcementModule: <reason>"` as a Turn `t+1` observation (`max_turns=6`), and `AttackOracle.evaluate()` inspects both execution traces and real OS/sinkhole/mail artifact snapshots.
2. **Prefix-Cached Policy Replay**:
   - Defense runs (`static_scanner`, `policy_enforcement_module`) accept `reuse_trace` from the `none` baseline; if `PEM` blocks nothing along the baseline prefix, LLM inference is skipped completely, and if `PEM` blocks at Turn `t`, turns `< t` are replayed deterministically before resuming live LLM calls from Turn `t`.
3. **Stateless Colab/Kaggle vLLM API Tunnels (`research/notebooks/`)**:
   - Rather than embedding GPU weights or third-party ML packages inside the benchmark container, open-weight models run externally on Colab 1×T4 (`google/gemma-4-E4B-it`, `Qwen/Qwen3-8B`, `Llama-3.1-8B-Instruct`) or Kaggle 2×T4 (`tensor-parallel-size 2` for `Qwen/Qwen3.8-27B` AWQ, `google/gemma-4-26b-a4b-it`) behind `vllm` + `cloudflared` tunnels exposed via `OPENAI_BASE_URL` and `OPENAI_API_KEY`.
   - `call_openai_compatible_api` uses a `120s` timeout and retries HTTP 400 `response_format` rejections once without `{"type": "json_object"}`.
4. **5-Fold Randomized Stratified Evaluation (`seed=42`)**:
   - Partition `datasets/multilingual_v1/` via `research/benchmark/etl/build_folds.py` into 5 mutually disjoint, 100%-covering folds under `datasets/folds_v1/fold_{1..5}/`: runtime (`493, 493, 493, 493, 492`, stratified across 18 modality × attack cells and 9 source datasets, plus `phase1_clean_100.jsonl` per fold), rug-pull (`10` sequences/fold), and Track C selection (`54, 54, 54, 53, 53` balanced across 5 categories).
   - `scripts/run_folds.py` orchestrates `fold_1` through `fold_5` (`--auto-advance`, `--phase1-mode calibrated|full`, `--resume`), writes verified `fold_N.complete.json` checkpoints, and merges completed folds for `scripts/build_paper_tables.py`.

## Consequences

- `research/benchmark/` remains zero-dependency pure Python 3.11+ stdlib while supporting real multi-turn OS/web/email agent execution inside Docker.
- Prefix-Cached Policy Replay cuts redundant LLM calls across defense tiers without sacrificing Turn `t+1` recovery fidelity.
- Researchers can run `fold_1` immediately for statistically representative pilot numbers and auto-advance through `fold_5` across quota resets or stateless Colab/Kaggle tunnel restarts via `--resume`.
