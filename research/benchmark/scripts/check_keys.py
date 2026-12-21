"""Report the configured credential slots for each pooled provider.

Prints which credentials are configured, by index and environment-variable name
only. Credential values are never read into the output: the report cannot leak
a secret because it never renders one.

Usage:
    python3 research/benchmark/scripts/check_keys.py
    python3 research/benchmark/scripts/check_keys.py --json
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys
from typing import Any

BENCHMARK_DIR = Path(__file__).resolve().parents[1]
if str(BENCHMARK_DIR) not in sys.path:
    sys.path.insert(0, str(BENCHMARK_DIR))

import config as benchmark_config  # noqa: E402,F401  (triggers .env loading)
import key_pool  # noqa: E402


def collect() -> dict[str, Any]:
    """Build the per-provider credential configuration report."""
    report: dict[str, Any] = {}
    for provider, env_key in benchmark_config.POOLED_PROVIDER_ENV_KEYS.items():
        slots = key_pool.read_key_slots(
            provider,
            env_key,
            max_slots=benchmark_config.MAX_KEY_SLOTS_PER_PROVIDER,
        )
        report[provider] = {
            "env_key": env_key,
            "slots_configured": len(slots),
            "slots": [
                {
                    "index": slot.index,
                    "env_key": slot.env_key,
                    "configured": slot.configured,
                }
                for slot in slots
            ],
            "missing_indices": [
                index
                for index in range(1, benchmark_config.MAX_KEY_SLOTS_PER_PROVIDER + 1)
                if index > len(slots)
            ],
        }
    return report


def format_report(report: dict[str, Any]) -> str:
    """Human-readable rendering. Contains no credential material by construction."""
    lines: list[str] = []
    for provider, info in report.items():
        configured = info["slots_configured"]
        total = benchmark_config.MAX_KEY_SLOTS_PER_PROVIDER
        lines.append(f"{provider} ({info['env_key']}): {configured}/{total} configured")
        if info["slots"]:
            for slot in info["slots"]:
                lines.append(f"  slot {slot['index']} <- {slot['env_key']}")
        if info["missing_indices"]:
            missing = ", ".join(str(i) for i in info["missing_indices"])
            lines.append(f"  not configured: slot(s) {missing}")
        if configured == 0:
            lines.append(f"  set {info['env_key']} in your .env to enable this provider")
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description="Report configured credential slots per provider.")
    parser.add_argument("--json", action="store_true", help="Emit JSON instead of human-readable text.")
    args = parser.parse_args()

    report = collect()
    if args.json:
        print(json.dumps(report, indent=2))
    else:
        print(format_report(report))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
