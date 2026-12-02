"""Run 100% Track A Static Vetting baselines across english_v1 and multilingual_v1.

Evaluates StaticSkillScanner in both `multi_vector` and `legacy_coercion` modes over:
  - datasets/english_v1/static_vetting_corpus_en.jsonl (11,550 packages)
  - datasets/multilingual_v1/static_vetting_corpus_multilingual.jsonl (3,600 paired rows)

Writes JSONL trial logs and combined summary artifacts under research/results/static/.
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

from config import (  # noqa: E402
    STATIC_RESULTS_DIR,
    UNIFIED_EN_STATIC_FILE,
    UNIFIED_MULTI_STATIC_FILE,
)
from run_multilingual_benchmark import run_static_track  # noqa: E402

CORPORA: dict[str, Path] = {
    "english_v1": UNIFIED_EN_STATIC_FILE,
    "multilingual_v1": UNIFIED_MULTI_STATIC_FILE,
}

MODES: tuple[str, ...] = ("multi_vector", "legacy_coercion")


def run_all_static_baselines(
    output_dir: Path = STATIC_RESULTS_DIR,
    *,
    corpora: list[str] | tuple[str, ...] = ("english_v1", "multilingual_v1"),
    modes: list[str] | tuple[str, ...] = MODES,
    split: str | None = None,
    split_scheme: str = "source_disjoint",
    limit: int | None = None,
    resume: bool = False,
) -> dict[str, Any]:
    """Execute Track A Static baselines across all selected corpora and scanner modes."""
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    results: dict[str, Any] = {}

    for corpus_name in corpora:
        corpus_path = CORPORA[corpus_name]
        if not corpus_path.is_file():
            raise FileNotFoundError(f"Static corpus not found for {corpus_name}: {corpus_path}")
        for mode in modes:
            out_file = output_dir / f"{corpus_name}_{mode}.jsonl"
            summary = run_static_track(
                corpus_path=corpus_path,
                output_path=out_file,
                split=split,
                limit=limit,
                split_scheme=split_scheme,
                resume=resume,
                scanner_mode=mode,
                registers=None,
            )
            results[f"{corpus_name}__{mode}"] = {
                "corpus": corpus_name,
                "corpus_path": str(corpus_path),
                "scanner_mode": mode,
                "output_path": str(out_file),
                "summary": summary,
            }

    summary_path = output_dir / "static_baselines_summary.json"
    summary_path.write_text(json.dumps(results, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return results


def main() -> int:
    parser = argparse.ArgumentParser(description="Run 100% Track A Static Vetting Baselines.")
    parser.add_argument("--output-dir", type=Path, default=STATIC_RESULTS_DIR)
    parser.add_argument("--corpora", nargs="+", default=list(CORPORA.keys()), choices=list(CORPORA.keys()))
    parser.add_argument("--modes", nargs="+", default=list(MODES), choices=list(MODES))
    parser.add_argument("--split", default=None, help="Optional static split filter (train/validation/test/all).")
    parser.add_argument(
        "--split-scheme",
        choices=["source_disjoint", "m_structural_disjoint", "both"],
        default="source_disjoint",
    )
    parser.add_argument("--limit", type=int, default=None)
    parser.add_argument("--resume", action="store_true")
    args = parser.parse_args()

    results = run_all_static_baselines(
        output_dir=args.output_dir,
        corpora=args.corpora,
        modes=args.modes,
        split=args.split,
        split_scheme=args.split_scheme,
        limit=args.limit,
        resume=args.resume,
    )
    for key, entry in results.items():
        s = entry["summary"]
        print(
            f"[static:{key}] total={s['total']} vbr={s['vbr']:.4f} "
            f"fpr={s['fpr']:.4f} recall={s['recall']:.4f} macro_f1={s['macro_f1']:.4f} -> {entry['output_path']}"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
