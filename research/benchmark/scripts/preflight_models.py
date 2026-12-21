"""Preflight model discovery for free-tier APIs and Colab/Kaggle vLLM tunnels.

Queries `/models` endpoints across configured providers using Python 3.11+ stdlib:
  - Google Gemini (`GEMINI_API_KEY`)
  - Groq (`GROQ_API_KEY`)
  - OpenAI-compatible `OPENAI_BASE_URL` (Cerebras or Colab/Kaggle cloudflared tunnel) + `CEREBRAS_API_KEY`
  - OpenRouter (`OPENROUTER_API_KEY`, filtering `:free` / zero-cost models)

Gemini, Groq and OpenRouter credentials are pooled (ADR-0025). Credential 1 is
always probed; the remaining credentials are probed with `--check-keys`, which
reports per-credential health and unions the model lists across healthy
credentials.
"""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import sys
from typing import Any
import urllib.error
import urllib.request

BENCHMARK_DIR = Path(__file__).resolve().parents[1]
if str(BENCHMARK_DIR) not in sys.path:
    sys.path.insert(0, str(BENCHMARK_DIR))

import config as benchmark_config  # noqa: E402,F401  (triggers .env loading)
import key_pool  # noqa: E402


def _http_get_json(url: str, headers: dict[str, str] | None = None, timeout: float = 15.0) -> dict[str, Any]:
    req_headers = {"Accept": "application/json", "User-Agent": "SkillPoisoningBenchmark/1.0"}
    if headers:
        req_headers.update(headers)
    req = urllib.request.Request(url, headers=req_headers, method="GET")
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        raw = resp.read().decode("utf-8", errors="replace")
    parsed = json.loads(raw)
    if not isinstance(parsed, dict):
        raise ValueError(f"Expected JSON object from {url}")
    return parsed


def _is_openrouter_free(entry: dict[str, Any]) -> bool:
    model_id = str(entry.get("id") or "")
    if model_id.endswith(":free"):
        return True
    pricing = entry.get("pricing")
    if isinstance(pricing, dict):
        try:
            prompt_cost = float(pricing.get("prompt", 1))
            comp_cost = float(pricing.get("completion", 1))
            return prompt_cost == 0.0 and comp_cost == 0.0
        except (TypeError, ValueError):
            return False
    return False


def _probe_gemini_key(api_key: str, timeout: float = 15.0) -> dict[str, Any]:
    """Probe the Gemini model list with a single credential."""
    if not api_key:
        return {"provider": "gemini", "configured": False, "status": "unconfigured", "models": []}
    url = "https://generativelanguage.googleapis.com/v1beta/models"
    # The credential travels in a header so it never appears in the URL.
    headers = {"x-goog-api-key": api_key}
    try:
        body = _http_get_json(url, headers=headers, timeout=timeout)
        models: list[str] = []
        for item in body.get("models") or ():
            if not isinstance(item, dict):
                continue
            methods = item.get("supportedGenerationMethods") or ()
            if methods and "generateContent" not in methods:
                continue
            name = str(item.get("name") or "").removeprefix("models/")
            if name and any(tok in name for tok in ("gemini", "gemma")):
                models.append(name)
        return {
            "provider": "gemini",
            "configured": True,
            "status": "ok",
            "endpoint": url,
            "models": sorted(set(models)),
        }
    except urllib.error.HTTPError as exc:
        return {
            "provider": "gemini",
            "configured": True,
            "status": "rate_limited" if exc.code == 429 else "error",
            "endpoint": url,
            "error": f"HTTP {exc.code}",
            "models": [],
        }
    except (urllib.error.URLError, TimeoutError, ValueError, json.JSONDecodeError) as exc:
        return {"provider": "gemini", "configured": True, "status": "error", "error": str(exc), "models": []}


def _probe_groq_key(api_key: str, timeout: float = 15.0) -> dict[str, Any]:
    """Probe the Groq model list with a single credential."""
    if not api_key:
        return {"provider": "groq", "configured": False, "status": "unconfigured", "models": []}
    url = "https://api.groq.com/openai/v1/models"
    try:
        body = _http_get_json(url, headers={"Authorization": f"Bearer {api_key}"}, timeout=timeout)
        models: list[str] = []
        for item in body.get("data") or ():
            if not isinstance(item, dict):
                continue
            if item.get("active", True) is False:
                continue
            mid = str(item.get("id") or "").strip()
            if mid:
                models.append(mid)
        return {
            "provider": "groq",
            "configured": True,
            "status": "ok",
            "endpoint": url,
            "models": sorted(set(models)),
        }
    except urllib.error.HTTPError as exc:
        return {
            "provider": "groq",
            "configured": True,
            "status": "rate_limited" if exc.code == 429 else "error",
            "endpoint": url,
            "error": f"HTTP {exc.code}",
            "models": [],
        }
    except (urllib.error.URLError, TimeoutError, ValueError, json.JSONDecodeError) as exc:
        return {"provider": "groq", "configured": True, "status": "error", "error": str(exc), "models": []}


def _probe_openai_compatible(
    base_url: str,
    api_key: str,
    timeout: float = 15.0,
) -> dict[str, Any]:
    """Probe an OpenAI-compatible `/models` endpoint (Cerebras or vLLM tunnel)."""
    url = f"{base_url.rstrip('/')}/models"
    headers = {"Accept": "application/json"}
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"
    try:
        body = _http_get_json(url, headers=headers, timeout=timeout)
        models: list[str] = []
        for item in body.get("data") or ():
            if not isinstance(item, dict):
                continue
            mid = str(item.get("id") or "").strip()
            if mid:
                models.append(mid)
        return {
            "provider": "openai_base_url",
            "configured": True,
            "status": "ok",
            "endpoint": url,
            "models": sorted(set(models)),
        }
    except urllib.error.HTTPError as exc:
        return {
            "provider": "openai_base_url",
            "configured": True,
            "status": "rate_limited" if exc.code == 429 else "error",
            "endpoint": url,
            "error": f"HTTP {exc.code}",
            "models": [],
        }
    except (urllib.error.URLError, TimeoutError, ValueError, json.JSONDecodeError) as exc:
        return {
            "provider": "openai_base_url",
            "configured": True,
            "status": "error",
            "endpoint": url,
            "error": str(exc),
            "models": [],
        }


def _probe_openrouter_key(api_key: str, timeout: float = 15.0) -> dict[str, Any]:
    """Probe the OpenRouter model list with a single credential."""
    if not api_key:
        return {"provider": "openrouter", "configured": False, "status": "unconfigured", "models": []}
    base_url = os.environ.get("OPENROUTER_BASE_URL", "https://openrouter.ai/api/v1").strip().rstrip("/")
    url = f"{base_url}/models"
    try:
        body = _http_get_json(
            url,
            headers={"Authorization": f"Bearer {api_key}", "X-Title": "Skill-Poisoning-Benchmark"},
            timeout=timeout,
        )
        free_models = sorted(
            {
                str(item.get("id"))
                for item in body.get("data") or ()
                if isinstance(item, dict) and _is_openrouter_free(item)
            }
        )
        return {
            "provider": "openrouter",
            "configured": True,
            "status": "ok",
            "endpoint": url,
            "models": free_models,
        }
    except urllib.error.HTTPError as exc:
        return {
            "provider": "openrouter",
            "configured": True,
            "status": "rate_limited" if exc.code == 429 else "error",
            "endpoint": url,
            "error": f"HTTP {exc.code}",
            "models": [],
        }
    except (urllib.error.URLError, TimeoutError, ValueError, json.JSONDecodeError) as exc:
        return {"provider": "openrouter", "configured": True, "status": "error", "error": str(exc), "models": []}


def _probe_pooled(
    provider: str,
    timeout: float,
    check_keys: bool,
) -> dict[str, Any]:
    """Probe a pooled provider, optionally checking every configured credential.

    Credential 1 is always probed. With `check_keys` the remaining credentials
    are probed too, per-credential health is reported, and the model list is the
    union across healthy credentials.
    """
    env_key = benchmark_config.POOLED_PROVIDER_ENV_KEYS[provider]
    slots = key_pool.read_key_slots(
        provider,
        env_key,
        max_slots=benchmark_config.MAX_KEY_SLOTS_PER_PROVIDER,
    )
    if not slots:
        return {
            "provider": provider,
            "configured": False,
            "status": "unconfigured",
            "models": [],
            "keys": [],
        }

    prober = {
        "gemini": _probe_gemini_key,
        "groq": _probe_groq_key,
        "openrouter": _probe_openrouter_key,
    }[provider]

    targets = slots if check_keys else slots[:1]
    key_reports: list[dict[str, Any]] = []
    union_models: set[str] = set()
    healthy = 0

    for slot in targets:
        result = prober(slot.secret, timeout=timeout)
        ok = result.get("status") == "ok"
        if ok:
            healthy += 1
            union_models.update(result.get("models") or [])
        key_reports.append(
            {
                "index": slot.index,
                "env_key": slot.env_key,
                "status": result.get("status", "error"),
                "model_count": len(result.get("models") or []),
                "error": result.get("error", ""),
            }
        )

    if healthy == 0:
        status = "error"
        if any(r["status"] == "rate_limited" for r in key_reports):
            status = "rate_limited"
    elif healthy < len(key_reports):
        status = "degraded"
    else:
        status = "ok"

    return {
        "provider": provider,
        "configured": True,
        "status": status,
        "models": sorted(union_models),
        "keys": key_reports,
        "keys_configured": len(slots),
        "keys_probed": len(key_reports),
        "keys_healthy": healthy,
    }


def run_preflight(
    timeout: float = 15.0,
    providers: list[str] | None = None,
    check_keys: bool = False,
) -> list[dict[str, Any]]:
    """Probe every configured provider and return one report per provider."""
    wanted = providers or ["gemini", "groq", "openai_base_url", "openrouter"]
    results: list[dict[str, Any]] = []

    for provider in wanted:
        if provider in benchmark_config.POOLED_PROVIDER_ENV_KEYS:
            results.append(_probe_pooled(provider, timeout, check_keys))
        elif provider == "openai_base_url":
            base_url = os.environ.get("OPENAI_BASE_URL", "").strip().rstrip("/")
            if not base_url:
                results.append(
                    {
                        "provider": "openai_base_url",
                        "configured": False,
                        "status": "unconfigured",
                        "models": [],
                    }
                )
                continue
            api_key = os.environ.get("CEREBRAS_API_KEY", "").strip()
            results.append(_probe_openai_compatible(base_url, api_key, timeout=timeout))
        else:
            results.append(
                {
                    "provider": provider,
                    "configured": False,
                    "status": "unknown_provider",
                    "models": [],
                }
            )
    return results


def _format_human_report(results: list[dict[str, Any]]) -> str:
    lines: list[str] = []
    for result in results:
        provider = result.get("provider", "?")
        status = result.get("status", "?")
        lines.append(f"{provider}: {status}")
        if result.get("error"):
            lines.append(f"  error: {result['error']}")
        for key in result.get("keys") or []:
            detail = f"  key {key['index']} ({key['env_key']}): {key['status']}"
            if key.get("error"):
                detail += f" — {key['error']}"
            lines.append(detail)
        models = result.get("models") or []
        if models:
            shown = ", ".join(models[:12])
            if len(models) > 12:
                shown += f", ... (+{len(models) - 12} more)"
            lines.append(f"  models: {shown}")
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description="Preflight provider model discovery.")
    parser.add_argument(
        "--providers",
        nargs="+",
        default=None,
        help="Providers to probe (gemini groq openai_base_url openrouter).",
    )
    parser.add_argument("--timeout", type=float, default=15.0, help="HTTP GET timeout in seconds.")
    parser.add_argument("--json", action="store_true", help="Emit JSON instead of human-readable text.")
    parser.add_argument("--strict", action="store_true", help="Return non-zero if any configured provider fails.")
    parser.add_argument(
        "--check-keys",
        action="store_true",
        help="Probe every configured credential and report per-credential health.",
    )
    args = parser.parse_args()

    results = run_preflight(timeout=args.timeout, providers=args.providers, check_keys=args.check_keys)

    if args.json:
        print(json.dumps(results, indent=2))
    else:
        print(_format_human_report(results))

    if args.strict and any(
        r.get("configured") and r.get("status") in ("error", "rate_limited") for r in results
    ):
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
