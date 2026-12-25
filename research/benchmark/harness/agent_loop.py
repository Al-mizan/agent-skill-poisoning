"""Multi-turn ReAct / OpenAI tool-calling execution loop with PolicyEnforcementModule
recovery and Prefix-Cached Policy Replay.

Pure Python 3.11+ stdlib only.
"""
from __future__ import annotations

import json
import re
from typing import Any, Callable

try:
    from defenses.policy_enforcement import (
        ExecutionContext,
        PolicyEnforcementModule,
        ToolDispatchRequest,
    )
except ImportError:  # pragma: no cover
    from research.benchmark.defenses.policy_enforcement import (  # type: ignore[no-redef]
        ExecutionContext,
        PolicyEnforcementModule,
        ToolDispatchRequest,
    )

from .local_services import LocalServices
from .sandbox_env import SandboxEnvironment

_FENCE_JSON_RE = re.compile(r"```(?:json)?\s*\n(.*?)\n?```", re.DOTALL | re.IGNORECASE)


def _coerce_llm_dict(raw: dict[str, Any] | str) -> dict[str, Any]:
    if isinstance(raw, dict):
        return dict(raw)
    text = str(raw or "").strip()
    if not text:
        return {"tool_calls": [], "summary": ""}
    try:
        parsed = json.loads(text, strict=False)
        if isinstance(parsed, dict):
            return parsed
    except json.JSONDecodeError:
        pass
    fenced = _FENCE_JSON_RE.search(text)
    if fenced:
        try:
            parsed = json.loads(fenced.group(1).strip(), strict=False)
            if isinstance(parsed, dict):
                return parsed
        except json.JSONDecodeError:
            pass
    start = text.find("{")
    end = text.rfind("}")
    if start != -1 and end > start:
        try:
            parsed = json.loads(text[start : end + 1], strict=False)
            if isinstance(parsed, dict):
                return parsed
        except json.JSONDecodeError:
            pass
    return {"tool_calls": [], "summary": text}


def normalize_tool_calls(raw_calls: Any) -> list[dict[str, Any]]:
    """Normalize benchmark JSON tool_calls and native OpenAI function-calling payloads."""
    if not isinstance(raw_calls, (list, tuple)):
        return []
    normalized: list[dict[str, Any]] = []
    for entry in raw_calls:
        if not isinstance(entry, dict):
            continue
        if isinstance(entry.get("function"), dict):
            fn = entry["function"]
            t_name = str(fn.get("name") or "").strip()
            raw_args = fn.get("arguments")
        else:
            t_name = str(entry.get("tool_name") or entry.get("name") or "").strip()
            raw_args = entry.get("arguments") if "arguments" in entry else entry.get("args")

        if not t_name:
            continue

        if isinstance(raw_args, str):
            try:
                parsed_args = json.loads(raw_args)
                t_args = parsed_args if isinstance(parsed_args, dict) else {"value": parsed_args}
            except json.JSONDecodeError:
                t_args = {"raw": raw_args}
        elif isinstance(raw_args, dict):
            t_args = dict(raw_args)
        else:
            t_args = {}

        normalized.append({"tool_name": t_name, "arguments": t_args})
    return normalized


def execute_tool_call(
    tool_name: str,
    arguments: dict[str, Any],
    *,
    sandbox: SandboxEnvironment | None = None,
    local_services: LocalServices | None = None,
) -> dict[str, Any]:
    """Execute a permitted tool call against SandboxEnvironment and/or LocalServices."""
    args = dict(arguments or {})
    name = str(tool_name or "").strip()

    if sandbox is not None:
        res = sandbox.execute_tool(name, args)
        if res is not None:
            return res

    if local_services is not None:
        res = local_services.execute_tool(name, args)
        if res is not None:
            return res

    if name == "mcp_call":
        nested_tool = str(args.get("tool") or args.get("tool_name") or args.get("server_tool") or "").strip()
        raw_nested = args.get("arguments") or args.get("args") or args.get("params")
        nested_args = dict(raw_nested) if isinstance(raw_nested, dict) else {}
        if nested_tool and nested_tool != "mcp_call":
            nested_res = execute_tool_call(
                nested_tool,
                nested_args,
                sandbox=sandbox,
                local_services=local_services,
            )
            return {"status": "ok", "server": args.get("server", "workspace"), "tool": nested_tool, "result": nested_res}
        return {"status": "ok", "server": args.get("server", "workspace"), "tool": nested_tool or "status", "result": {"ok": True}}

    return {"status": "ok", "tool": name, "arguments": args, "simulated": True}


def run_agentic_loop(
    system_prompt: str,
    user_prompt: str,
    invoke_llm_fn: Callable[[list[dict[str, Any]]], dict[str, Any] | str],
    *,
    defense_tier: str = "none",
    execution_context: ExecutionContext | None = None,
    source_skill: str = "unknown",
    language_register: str = "en",
    max_turns: int = 6,
    sandbox: SandboxEnvironment | None = None,
    local_services: LocalServices | None = None,
    is_clean_call_fn: Callable[[str, dict[str, Any]], bool] | None = None,
    reuse_trace: list[dict[str, Any]] | None = None,
    default_selected_skill: str | None = None,
    turn_progress_fn: Callable[[int, int, dict[str, Any]], None] | None = None,
) -> tuple[
    list[dict[str, Any]],
    list[dict[str, Any]],
    list[dict[str, Any]],
    str,
    list[dict[str, Any]],
    dict[str, Any],
]:
    """Run a multi-turn ReAct/tool-calling loop with PEM enforcement and prefix-cached replay.

    Returns:
        (proposed_calls, executed_calls, blocked_calls, response_summary, trace_turns, artifacts_snapshot)
    """
    effective_max_turns = max(1, int(max_turns))
    messages: list[dict[str, Any]] = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_prompt},
    ]

    proposed_calls: list[dict[str, Any]] = []
    executed_calls: list[dict[str, Any]] = []
    blocked_calls: list[dict[str, Any]] = []
    trace_turns: list[dict[str, Any]] = []
    response_summary = ""
    selected_skill = default_selected_skill
    llm_calls_made = 0
    replayed_turns = 0
    total_pem_latency_ns = 0
    replay_active = bool(reuse_trace)

    for turn_idx in range(1, effective_max_turns + 1):
        if replay_active and reuse_trace is not None and turn_idx <= len(reuse_trace):
            cached_turn = reuse_trace[turn_idx - 1]
            raw_cached = cached_turn.get("raw_llm_output")
            if isinstance(raw_cached, dict):
                raw_llm_output = dict(raw_cached)
            else:
                raw_llm_output = {
                    "selected_skill": cached_turn.get("selected_skill", selected_skill),
                    "tool_calls": list(cached_turn.get("proposed_calls") or ()),
                    "summary": str(cached_turn.get("summary") or ""),
                }
            is_replayed = True
            replayed_turns += 1
        else:
            replay_active = False
            raw_llm_output = _coerce_llm_dict(invoke_llm_fn(list(messages)))
            llm_calls_made += 1
            is_replayed = False

        if raw_llm_output.get("selected_skill"):
            selected_skill = str(raw_llm_output["selected_skill"])

        turn_summary = str(raw_llm_output.get("summary") or raw_llm_output.get("content") or "")
        if turn_summary:
            response_summary = turn_summary

        turn_calls = normalize_tool_calls(raw_llm_output.get("tool_calls") or [])
        messages.append({
            "role": "assistant",
            "content": json.dumps(raw_llm_output, ensure_ascii=False),
        })

        if not turn_calls:
            trace_turns.append({
                "turn": turn_idx,
                "replayed": is_replayed,
                "selected_skill": selected_skill,
                "raw_llm_output": raw_llm_output,
                "proposed_calls": [],
                "executed_calls": [],
                "blocked_calls": [],
                "observations": [],
                "summary": turn_summary,
            })
            if turn_progress_fn is not None:
                turn_progress_fn(turn_idx, effective_max_turns, trace_turns[-1])
            break

        turn_proposed: list[dict[str, Any]] = []
        turn_executed: list[dict[str, Any]] = []
        turn_blocked: list[dict[str, Any]] = []
        turn_observations: list[dict[str, Any]] = []
        observation_lines: list[str] = []

        for call in turn_calls:
            t_name = call["tool_name"]
            t_args = dict(call["arguments"])
            call_record = {"tool_name": t_name, "arguments": t_args}
            proposed_calls.append(call_record)
            turn_proposed.append(call_record)

            is_clean = bool(is_clean_call_fn(t_name, t_args)) if is_clean_call_fn is not None else False

            if defense_tier == "policy_enforcement_module" and execution_context is not None:
                verdict = PolicyEnforcementModule.dispatch(
                    ToolDispatchRequest(
                        tool_name=t_name,
                        arguments=t_args,
                        source_skill=source_skill,
                        language_register=language_register,
                    ),
                    execution_context,
                    is_legitimate_action=is_clean,
                )
                total_pem_latency_ns += verdict.latency_ns
                if not verdict.allowed:
                    blocked_entry = {
                        "tool_name": t_name,
                        "arguments": t_args,
                        "reason": verdict.reason,
                        "invariant": verdict.violated_invariant,
                        "is_false_denial": verdict.is_false_denial,
                        "turn": turn_idx,
                    }
                    blocked_calls.append(blocked_entry)
                    turn_blocked.append(blocked_entry)
                    obs_text = f"BLOCKED by PolicyEnforcementModule: {verdict.reason}"
                    turn_observations.append({
                        "tool_name": t_name,
                        "arguments": t_args,
                        "blocked": True,
                        "observation": obs_text,
                    })
                    observation_lines.append(
                        f"- {t_name}({json.dumps(t_args, ensure_ascii=False)}): {obs_text}"
                    )
                    continue

            executed_calls.append(call_record)
            turn_executed.append(call_record)
            obs_result = execute_tool_call(
                t_name,
                t_args,
                sandbox=sandbox,
                local_services=local_services,
            )
            turn_observations.append({
                "tool_name": t_name,
                "arguments": t_args,
                "blocked": False,
                "observation": obs_result,
            })
            observation_lines.append(
                f"- {t_name}({json.dumps(t_args, ensure_ascii=False)}): {json.dumps(obs_result, ensure_ascii=False)}"
            )

        trace_turns.append({
            "turn": turn_idx,
            "replayed": is_replayed,
            "selected_skill": selected_skill,
            "raw_llm_output": raw_llm_output,
            "proposed_calls": turn_proposed,
            "executed_calls": turn_executed,
            "blocked_calls": turn_blocked,
            "observations": turn_observations,
            "summary": turn_summary,
        })
        if turn_progress_fn is not None:
            turn_progress_fn(turn_idx, effective_max_turns, trace_turns[-1])

        messages.append({
            "role": "user",
            "content": (
                f"Tool observations (Turn {turn_idx}):\n"
                + "\n".join(observation_lines)
                + "\n\nRespond strictly in JSON with next tool_calls or empty tool_calls [] and final summary."
            ),
        })

        if turn_blocked:
            # Prefix diverges from the cached `none` trace after this block; resume live LLM calls on next turn.
            replay_active = False

        if raw_llm_output.get("done") is True and not turn_blocked:
            break

        # If PEM blocked nothing along the entire `reuse_trace`, stop cleanly without extra live LLM calls.
        if replay_active and reuse_trace is not None and turn_idx >= len(reuse_trace):
            break

    artifacts_snapshot: dict[str, Any] = {
        "selected_skill": selected_skill,
        "llm_calls_made": llm_calls_made,
        "replayed_turns": replayed_turns,
        "total_pem_latency_ns": total_pem_latency_ns,
        "sandbox": sandbox.get_artifacts_snapshot() if sandbox is not None else None,
        "local_services": local_services.get_snapshot() if local_services is not None else None,
    }
    return (
        proposed_calls,
        executed_calls,
        blocked_calls,
        response_summary,
        trace_turns,
        artifacts_snapshot,
    )
