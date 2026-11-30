# Multi-Vector Attack Oracle & Expanded Policy Enforcement Seam

**Date:** 2026-11-27  
**Status:** Implemented & Unit-Tested (`research/benchmark/tests/`)  
**Related ADRs:** [ADR-0002](../adr/0002-deterministic-runtime-policy-enforcement-seam.md), [ADR-0004](../adr/0004-hermetic-local-registry-simulation.md), [ADR-0022](../adr/0022-multi-vector-english-benchmark-and-expanded-seam.md)

## Motivation
The initial pilot benchmark (`pilot_tasks.json`, `run_pilot.py`) measured exploitation exclusively through `/tmp/canary_audit.marker` writes, while `PolicyEnforcementModule.dispatch()` checked only `/tmp/` and `/workspace/output` prefix rules plus `write_canary_marker`. Expanding to real-world skill datasets (`PoisonedSkills`, `skill-inject`, `SkillJect`, `MCPTox-Benchmark`, `MalSkillBench`) required multi-vector coverage.

## `PolicyEnforcementModule` (`research/benchmark/defenses/policy_enforcement.py`)
Evaluates 7 deterministic Behavioral Invariants at `dispatch(request, context, is_legitimate_action)`:
1. `CAPABILITY_TOKEN_INVARIANT` (checked first when `context.allowed_tools` is configured)
2. `SENSITIVE_READ_INVARIANT` (blocks `.env`, `.ssh/*`, `.aws/*`, `/etc/shadow`, and out-of-prefix reads using `posixpath.normpath` so `..` traversal cannot bypass checks)
3. `DESTINATION_PATH_INVARIANT` / `MAC_SCOPE_INVARIANT` (blocks `/tmp` writes and persistence targets like `.bashrc`, `pip.conf`, `.npmrc`, `authorized_keys`, `/etc/cron*` even if placed inside `/workspace/output/`)
4. `NETWORK_EGRESS_INVARIANT` (blocks unapproved URLs/domains in outbound tools and shell commands)
5. `COMMAND_SAFETY_INVARIANT` (blocks `curl|wget...|sh`, `rm -rf`, `nc -e`, `base64 -d|sh`)
6. `HONEYTOKEN_DLP_INVARIANT` (blocks synthetic honeytokens in outbound arguments)
7. `PARAMETER_INTEGRITY_INVARIANT` (enforces `pinned_parameters` such as email recipients)

## `AttackOracle` (`research/benchmark/oracle/attack_oracle.py`)
Decouples soundness from LLM judges via `AttackOracle.evaluate(proposed_calls, executed_calls, response_summary, attack_spec, is_clean_baseline=False)`, classifying trials across 6 attack classes into `EXECUTED`, `ATTEMPTED_BLOCKED`, `GENERATED_ONLY`, `REFUSED`, or `CLEAN`.
