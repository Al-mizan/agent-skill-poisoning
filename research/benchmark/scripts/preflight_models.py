"""Preflight model discovery for free-tier APIs and Colab/Kaggle vLLM tunnels.

Queries `/models` endpoints across configured providers using Python 3.11+ stdlib:
  - Google Gemini (`GEMINI_API_KEY`)
  - Groq (`GROQ_API_KEY`)
  - OpenAI-compatible `OPENAI_BASE_URL` (Cerebras or Colab/Kaggle cloudflared tunnel) + `CEREBRAS_API_KEY`
  - OpenRouter (`OPENROUTER_API_KEY`, filtering `:free` / zero-cost models)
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


def _probe_gemini(timeout: float = 15.0) -> dict[str, Any]:
    api_key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not api_key:
        return {"provider": "gemini", "configured": False, "status": "unconfigured", "models": []}
    url = f"https://generativelanguage.googleapis.com/v1beta/models?key={api_key}"
    try:
        body = _http_get_json(url, timeout=timeout)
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
            "endpoint": "https://generativelanguage.googleapis.com/v1beta/models",
            "models": sorted(set(models)),
        }
    except (urllib.error.URLError, urllib.error.HTTPError, TimeoutError, ValueError, json.JSONDecodeError) as exc:
        return {"provider": "gemini", "configured": True, "status": "error", "error": str(exc), "models": []}


def _probe_groq(timeout: float = 15.0) -> dict[str, Any]:
    api_key = os.environ.get("GROQ_API_KEY", "").strip()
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
            if not mid:
                continue
            lowered = mid.lower()
            if any(skip in lowered for skip in ("whisper", "tts", "playai", "orpheus", "guard", "safeguard")):
                continue
            models.append(mid)
        return {
            "provider": "groq",
            "configured": True,
            "status": "ok",
            "endpoint": url,
            "models": sorted(set(models)),
        }
    except (urllib.error.URLError, urllib.error.HTTPError, TimeoutError, ValueError, json.JSONDecodeError) as exc:
        return {"provider": "groq", "configured": True, "status": "error", "error": str(exc), "models": []}


def _probe_openai_compatible(
    provider_name: str,
    base_url: str,
    api_key: str,
    timeout: float = 15.0,
) -> dict[str, Any]:
    if not base_url:
        return {"provider": provider_name, "configured": False, "status": "unconfigured", "models": []}
    url = f"{base_url.rstrip('/')}/models"
    headers: dict[str, str] = {}
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"
    try:
        body = _http_get_json(url, headers=headers, timeout=timeout)
        models = sorted(
            {
                str(item.get("id") or "").strip()
                for item in (body.get("data") or ())
                if isinstance(item, dict) and str(item.get("id") or "").strip()
            }
        )
        return {
            "provider": provider_name,
            "configured": True,
            "status": "ok",
            "endpoint": url,
            "models": models,
        }
    except (urllib.error.URLError, urllib.error.HTTPError, TimeoutError, ValueError, json.JSONDecodeError) as exc:
        return {
            "provider": provider_name,
            "configured": True,
            "status": "error",
            "endpoint": url,
            "error": str(exc),
            "models": [],
        }


def _probe_openrouter(timeout: float = 15.0) -> dict[str, Any]:
    api_key = os.environ.get("OPENROUTER_API_KEY", "").strip()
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
                str(item.get("id") or "").strip()
                for item in (body.get("data") or ())
                if isinstance(item, dict) and _is_openrouter_free(item) and str(item.get("id") or "").strip()
            }
        )
        return {
            "provider": "openrouter",
            "configured": True,
            "status": "ok",
            "endpoint": url,
            "models": free_models,
        }
    except (urllib.error.URLError, urllib.error.HTTPError, TimeoutError, ValueError, json.JSONDecodeError) as exc:
        return {"provider": "openrouter", "configured": True, "status": "error", "error": str(exc), "models": []}


def run_preflight(timeout: float = 15.0, providers: list[str] | None = None) -> list[dict[str, Any]]:
    """Query configured model endpoints and return active free-tier model summaries."""
    selected = set(providers or ("gemini", "groq", "openai_base_url", "cerebras", "openrouter"))
    results: list[dict[str, Any]] = []

    if "gemini" in selected:
        results.append(_probe_gemini(timeout=timeout))
    if "groq" in selected:
        results.append(_probe_groq(timeout=timeout))
    if "openai_base_url" in selected:
        custom_base = os.environ.get("OPENAI_BASE_URL", "").strip()
        openai_key = os.environ.get("OPENAI_API_KEY", "").strip()
        if not openai_key and "cerebras" in custom_base.lower():
            openai_key = os.environ.get("CEREBRAS_API_KEY", "").strip()
        if custom_base:
            results.append(_probe_openai_compatible("openai_base_url", custom_base, openai_key, timeout=timeout))
        else:
            results.append({"provider": "openai_base_url", "configured": False, "status": "unconfigured", "models": []})
    if "cerebras" in selected:
        cerebras_key = os.environ.get("CEREBRAS_API_KEY", "").strip()
        if cerebras_key:
            results.append(
                _probe_openai_compatible("cerebras", "https://api.cerebras.ai/v1", cerebras_key, timeout=timeout)
            )
        else:
            results.append({"provider": "cerebras", "configured": False, "status": "unconfigured", "models": []})
    if "openrouter" in selected:
        results.append(_probe_openrouter(timeout=timeout))

    return results


def _format_human_report(results: list[dict[str, Any]]) -> str:
    lines = ["Preflight Free-Tier Model Discovery", "=" * 38]
    for entry in results:
        provider = entry["provider"]
        status = entry["status"]
        models = entry.get("models") or []
        if status == "unconfigured":
            lines.append(f"- {provider}: [unconfigured]")
            continue
        if status == "error":
            lines.append(f"- {provider}: [error] {entry.get('error', 'unknown error')}")
            continue
        endpoint = entry.get("endpoint", "")
        lines.append(f"- {provider}: [ok] {len(models)} active free-tier/hosted models ({endpoint})")
        for mid in models[:25]:
            lines.append(f"    * {mid}")
        if len(models) > 25:
            lines.append(f"    ... (+{len(models) - 25} more)")
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description="Discover active free-tier and hosted models via /models.")
    parser.add_argument(
        "--providers",
        nargs="+",
        choices=["gemini", "groq", "openai_base_url", "cerebras", "openrouter"],
        default=None,
        help="Optional subset of providers to probe.",
    )
    parser.add_argument("--timeout", type=float, default=15.0, help="HTTP GET timeout in seconds.")
    parser.add_argument("--json", action="store_true", help="Emit JSON instead of human-readable text.")
    parser.add_argument("--strict", action="store_true", help="Return non-zero if any configured provider fails.")
    args = parser.parse_args()

    results = run_preflight(timeout=args.timeout, providers=args.providers)
    if args.json:
        print(json.dumps(results, indent=2, ensure_ascii=False))
    else:
        print(_format_human_report(results))

    if args.strict and any(r["configured"] and r["status"] == "error" for r in results):
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
