"""Aggregate Track A Static and 5-Fold Runtime/Rug-Pull/Selection results into paper tables.

Reads logs from `research/results/static/` and `research/results/folds/`, summarizes them
via `summarize_results.py`, and writes Markdown, JSON, and LaTeX booktabs artifacts into
`research/results/tables/`.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import sys
from typing import Any

BENCHMARK_DIR = Path(__file__).resolve().parents[1]
if str(BENCHMARK_DIR) not in sys.path:
    sys.path.insert(0, str(BENCHMARK_DIR))

from config import FOLDS_RESULTS_DIR, STATIC_RESULTS_DIR, TABLES_RESULTS_DIR  # noqa: E402
from summarize_results import (  # noqa: E402
    _load_jsonl_records,
    render_latex_tables,
    summarize_records,
)


def _is_dry_run_model_dir(path: Path) -> bool:
    name = path.name.lower()
    return name.startswith("simulation__") or name.endswith("-dryrun")


def _load_single_root_fold_records(root: Path, merged_name: str, per_fold_name: str) -> list[dict[str, Any]]:
    merged_path = root / merged_name
    if merged_path.is_file() and merged_path.stat().st_size > 0:
        return _load_jsonl_records(merged_path)
    records: list[dict[str, Any]] = []
    for fold_dir in sorted(root.glob("fold_*")):
        if not fold_dir.is_dir():
            continue
        candidate = fold_dir / per_fold_name
        if candidate.is_file():
            records.extend(_load_jsonl_records(candidate))
    return records


def _load_fold_track_records(
    folds_dir: Path,
    merged_name: str,
    per_fold_name: str,
    *,
    include_dry_run: bool = False,
) -> list[dict[str, Any]]:
    records = _load_single_root_fold_records(folds_dir, merged_name, per_fold_name)
    for sub_dir in sorted(folds_dir.iterdir()):
        if not sub_dir.is_dir() or sub_dir.name.startswith("fold_"):
            continue
        if not include_dry_run and _is_dry_run_model_dir(sub_dir):
            continue
        records.extend(_load_single_root_fold_records(sub_dir, merged_name, per_fold_name))
    return records


def build_paper_tables(
    *,
    static_dir: Path = STATIC_RESULTS_DIR,
    folds_dir: Path = FOLDS_RESULTS_DIR,
    output_dir: Path = TABLES_RESULTS_DIR,
    include_dry_run: bool = False,
) -> dict[str, Any]:
    """Aggregate static and fold JSONL logs into Markdown, JSON, and LaTeX paper tables."""
    static_dir = Path(static_dir)
    folds_dir = Path(folds_dir)
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    report_json: dict[str, Any] = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "static_dir": str(static_dir),
        "folds_dir": str(folds_dir),
        "static": {},
        "folds": {},
    }
    md_sections: list[str] = ["# Benchmark Paper Tables", ""]
    tex_sections: list[str] = ["% Auto-generated paper tables from summarize_results.py", ""]

    if static_dir.is_dir():
        for jsonl_path in sorted(static_dir.glob("*.jsonl")):
            records = _load_jsonl_records(jsonl_path)
            if not records:
                continue
            name = jsonl_path.stem
            summary, md = summarize_records(records)
            tex = render_latex_tables(summary)
            report_json["static"][name] = summary
            md_sections.extend([f"# Static Track: {name}", "", md, ""])
            tex_sections.extend([f"% === Static Track: {name} ===", tex, ""])
            (output_dir / f"static_{name}.md").write_text(md + "\n", encoding="utf-8")
            (output_dir / f"static_{name}.tex").write_text(tex + "\n", encoding="utf-8")

    fold_tracks = (
        ("runtime", "merged_runtime.jsonl", "runtime.jsonl", "Runtime Track (2-Phase Rug-Pull)"),
        ("rug_pull", "merged_rug_pull.jsonl", "rug_pull.jsonl", "Progressive Rug-Pull Sequences"),
        ("selection", "merged_selection.jsonl", "selection.jsonl", "Track C Discovery & Selection Bias"),
    )
    if folds_dir.is_dir():
        for track_key, merged_name, per_fold_name, title in fold_tracks:
            records = _load_fold_track_records(
                folds_dir,
                merged_name,
                per_fold_name,
                include_dry_run=include_dry_run,
            )
            if not records:
                continue
            summary, md = summarize_records(records)
            tex = render_latex_tables(summary)
            report_json["folds"][track_key] = summary
            md_sections.extend([f"# {title}", "", md, ""])
            tex_sections.extend([f"% === {title} ===", tex, ""])
            (output_dir / f"{track_key}_tables.md").write_text(md + "\n", encoding="utf-8")
            (output_dir / f"{track_key}_tables.tex").write_text(tex + "\n", encoding="utf-8")

        manifest_path = folds_dir / "merged_manifest.json"
        if manifest_path.is_file():
            try:
                report_json["folds_manifest"] = json.loads(manifest_path.read_text(encoding="utf-8"))
            except (OSError, json.JSONDecodeError):
                pass
        model_manifests: dict[str, Any] = {}
        for sub_dir in sorted(folds_dir.iterdir()):
            if not sub_dir.is_dir() or sub_dir.name.startswith("fold_"):
                continue
            if not include_dry_run and _is_dry_run_model_dir(sub_dir):
                continue
            sub_manifest = sub_dir / "merged_manifest.json"
            if sub_manifest.is_file():
                try:
                    model_manifests[sub_dir.name] = json.loads(sub_manifest.read_text(encoding="utf-8"))
                except (OSError, json.JSONDecodeError):
                    pass
        if model_manifests:
            report_json["model_manifests"] = model_manifests

    combined_json_path = output_dir / "paper_tables.json"
    combined_md_path = output_dir / "paper_tables.md"
    combined_tex_path = output_dir / "paper_tables.tex"

    combined_json_path.write_text(
        json.dumps(report_json, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    combined_md_path.write_text("\n".join(md_sections).rstrip() + "\n", encoding="utf-8")
    combined_tex_path.write_text("\n".join(tex_sections).rstrip() + "\n", encoding="utf-8")

    return {
        "json_path": str(combined_json_path),
        "md_path": str(combined_md_path),
        "tex_path": str(combined_tex_path),
        "static_datasets": sorted(report_json["static"].keys()),
        "fold_tracks": sorted(report_json["folds"].keys()),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Build Markdown, JSON, and LaTeX paper tables.")
    parser.add_argument("--static-dir", type=Path, default=STATIC_RESULTS_DIR)
    parser.add_argument("--folds-dir", type=Path, default=FOLDS_RESULTS_DIR)
    parser.add_argument("--output-dir", type=Path, default=TABLES_RESULTS_DIR)
    parser.add_argument(
        "--include-dry-run",
        action="store_true",
        help="Include simulation__*/-dryrun model subdirectories under --folds-dir.",
    )
    args = parser.parse_args()

    result = build_paper_tables(
        static_dir=args.static_dir,
        folds_dir=args.folds_dir,
        output_dir=args.output_dir,
        include_dry_run=args.include_dry_run,
    )
    print(f"[tables] {json.dumps(result)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
