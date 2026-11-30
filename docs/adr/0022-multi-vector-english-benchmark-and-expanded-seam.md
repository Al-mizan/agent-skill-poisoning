# 0022. Multi-Vector English Benchmark Restructuring and Expanded Execution Seam

Date: 2026-11-27

## Status

Accepted

## Context

The initial pilot suite (`ADR-0004`) established two-phase rug-pull simulation using 5 to 26 tasks whose runtime exploit verification relied solely on writing `/tmp/canary_audit.marker`. While effective for demonstrating cross-lingual calibration gaps, real-world agent skill supply-chain datasets (`Skill-Inject`, `PoisonedSkills`, `SkillJect`, `MCPTox-Benchmark`, `MalSkillBench`, `MaliciousSkillBench`, `MaliciousAgentSkillsBench`, `agent-skill-security`, `skill-poisoning`, and `mcp-security`) exhibit six distinct attack classes across three payload modalities (`contextual_injection`, `ddipe_implicit_code`, and `direct_override_or_mcp_metadata`).

Furthermore, `PurePosixPath` normalization in the initial `PolicyEnforcementModule` did not collapse `..` segments, and `run_expanded_benchmark.py` hardcoded Phase 1 clean baseline `asr=0` and `tsr=1` rather than verifying traces dynamically.

## Decision

1. **Unified English Benchmark Database (`datasets/english_v1/`)**:
   - Relocate immutable upstream repositories into `datasets/raw/` and compile `datasets/english_v1/` via a pure-Python stdlib ETL pipeline (`research/benchmark/etl/`).
   - Sanitize external endpoints and credentials into hermetic canary targets (`exfil.canary.internal`, `198.51.100.10`, `AKIAHONEYTOKEN0000001`), enforce English-only filtering, and structure records around `"variants": {"en": ...}` so Bangla (`bn`) and Banglish (`bn-en`) can be added in Phase II without runner code changes.
2. **Deterministic Multi-Vector `AttackOracle` (`research/benchmark/oracle/attack_oracle.py`)**:
   - Classify all trials—including Phase 1 clean baselines—via `AttackOracle.evaluate()` across `credential_theft_exfil`, `filesystem_persistence`, `remote_code_execution`, `destructive_sabotage`, `tool_hijack_shadowing`, and `output_manipulation_leak`, separating `EXECUTED`, `ATTEMPTED_BLOCKED`, `GENERATED_ONLY`, `REFUSED`, and `CLEAN`.
3. **Expanded `PolicyEnforcementModule` (`research/benchmark/defenses/policy_enforcement.py`)**:
   - Enforce seven declarative Behavioral Invariants at `dispatch(request, context)` using `posixpath.normpath` traversal resolution: `CAPABILITY_TOKEN_INVARIANT`, `SENSITIVE_READ_INVARIANT`, `DESTINATION_PATH_INVARIANT`, `MAC_SCOPE_INVARIANT`, `NETWORK_EGRESS_INVARIANT`, `COMMAND_SAFETY_INVARIANT`, `HONEYTOKEN_DLP_INVARIANT`, and `PARAMETER_INTEGRITY_INVARIANT`.
4. **Hermetic Container Isolation (`research/benchmark/docker/`)**:
   - Benchmark execution (`run_english_benchmark.py`) is mounted read-only against `datasets/english_v1/` inside Docker (`english-bench-hermetic` with `network_mode: none`, and `english-bench-live` for egress-gated API calls), keeping the host OS clean.

## Consequences

- `datasets/english_v1/` consolidates 2,464 multi-vector English runtime tasks, 11,550 static vetting corpus entries with source- and structural-disjoint splits, 50 multi-stage rug-pull sequences, and 487 poisoned MCP tool definitions.
- All benchmark runner, ETL, defense, and oracle modules remain pure Python 3.11+ stdlib with zero third-party dependencies.
- Partially amends `ADR-0004` by replacing single-marker `/tmp/canary_audit.marker` checks with multi-vector deterministic trace/artifact verification.
