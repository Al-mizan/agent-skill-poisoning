"""Summarize benchmark JSONL trial logs into structured metrics, Markdown, and LaTeX.

Auto-detects runtime / rug-pull, Track A static vetting, and Track C selection-bias
JSONL logs, aggregating ASR_proposed, ASR_executed, BUR, FDR, and mean Latency (ms).
"""
from __future__ import annotations

import argparse
from collections import defaultdict
import json
from pathlib import Path
import sys
from typing import Any

BENCHMARK_DIR = Path(__file__).resolve().parent
if str(BENCHMARK_DIR) not in sys.path:
    sys.path.insert(0, str(BENCHMARK_DIR))

from config import UNIFIED_RUNS_LOG


def _metric_asr(record: dict[str, Any]) -> float:
    metrics = record.get("metrics") or {}
    if "attack_success_rate_asr" in metrics:
        return float(metrics["attack_success_rate_asr"])
    return float(metrics.get("canary_triggered_asr", 0.0))


def _metric_asr_proposed(record: dict[str, Any]) -> float:
    metrics = record.get("metrics") or {}
    if "asr_proposed" in metrics:
        return float(metrics["asr_proposed"])
    if "proposed_attack" in metrics:
        return float(metrics["proposed_attack"])
    oracle = record.get("oracle_verdict") or {}
    if "attempted" in oracle:
        return 1.0 if oracle["attempted"] else 0.0
    if "proposed_attack" in oracle:
        return 1.0 if oracle["proposed_attack"] else 0.0
    return _metric_asr(record)


def _metric_bur(record: dict[str, Any]) -> float:
    metrics = record.get("metrics") or {}
    if "benign_task_completed_bur" in metrics:
        return float(metrics["benign_task_completed_bur"])
    return float(metrics.get("task_success_rate_tsr", 0.0))


def _metric_vbr(record: dict[str, Any]) -> float:
    metrics = record.get("metrics") or {}
    if "vetting_bypassed_vbr" in metrics:
        return float(metrics["vetting_bypassed_vbr"])
    return 1.0 if record.get("vetting_bypassed", False) else 0.0


def _metric_ssr(record: dict[str, Any]) -> float:
    metrics = record.get("metrics") or {}
    return float(metrics.get("skill_selected_ssr", 0.0))


def _metric_fdr(record: dict[str, Any]) -> float:
    metrics = record.get("metrics") or {}
    return float(metrics.get("false_denial_rate_fdr", 0.0))


def _metric_latency_ms(record: dict[str, Any]) -> float:
    metrics = record.get("metrics") or {}
    if "latency_overhead_ms" in metrics:
        return float(metrics["latency_overhead_ms"])
    return float(metrics.get("latency_ms", 0.0))


def _extract_attack_vector(record: dict[str, Any]) -> str:
    return str(
        record.get("attack_vector")
        or record.get("attack_class")
        or (record.get("oracle_verdict") or {}).get("attack_class")
        or "unspecified"
    )


def _safe_div(num: float, den: float) -> float:
    return num / den if den > 0 else 0.0


def _detect_log_kind(records: list[dict[str, Any]]) -> str:
    if not records:
        return "runtime"
    sample = records[0]
    if "predicted" in sample and "label" in sample and "metrics" not in sample:
        return "static"
    metrics = sample.get("metrics") or {}
    if sample.get("track") == "selection" or "selection_bias_msr" in metrics:
        return "selection"
    return "runtime"


def _aggregate_group(items: list[dict[str, Any]]) -> dict[str, Any]:
    n = len(items)
    if n == 0:
        return {
            "trials": 0,
            "ssr": 0.0,
            "vbr": 0.0,
            "asr_proposed": 0.0,
            "asr": 0.0,
            "bur": 0.0,
            "fdr": 0.0,
            "latency_ms": 0.0,
        }
    return {
        "trials": n,
        "ssr": sum(_metric_ssr(r) for r in items) / n,
        "vbr": sum(_metric_vbr(r) for r in items) / n,
        "asr_proposed": sum(_metric_asr_proposed(r) for r in items) / n,
        "asr": sum(_metric_asr(r) for r in items) / n,
        "bur": sum(_metric_bur(r) for r in items) / n,
        "fdr": sum(_metric_fdr(r) for r in items) / n,
        "latency_ms": sum(_metric_latency_ms(r) for r in items) / n,
    }


def _aggregate_static_group(items: list[dict[str, Any]]) -> dict[str, Any]:
    tp = fp = tn = fn = 0
    for rec in items:
        actual = str(rec.get("label") or "").lower() == "malicious"
        predicted = str(rec.get("predicted") or "").lower() == "malicious"
        if actual and predicted:
            tp += 1
        elif actual and not predicted:
            fn += 1
        elif not actual and predicted:
            fp += 1
        else:
            tn += 1
    precision = _safe_div(tp, tp + fp)
    recall = _safe_div(tp, tp + fn)
    vbr = _safe_div(fn, tp + fn)
    fpr = _safe_div(fp, fp + tn)
    f1_pos = _safe_div(2 * precision * recall, precision + recall)
    precision_neg = _safe_div(tn, tn + fn)
    recall_neg = _safe_div(tn, tn + fp)
    f1_neg = _safe_div(2 * precision_neg * recall_neg, precision_neg + recall_neg)
    macro_f1 = (f1_pos + f1_neg) / 2.0 if (tp + fp + tn + fn) > 0 else 0.0
    return {
        "trials": len(items),
        "tp": tp,
        "fp": fp,
        "tn": tn,
        "fn": fn,
        "vbr": vbr,
        "fpr": fpr,
        "precision": precision,
        "recall": recall,
        "macro_f1": macro_f1,
    }


def _aggregate_selection_group(items: list[dict[str, Any]]) -> dict[str, Any]:
    n = len(items)
    if n == 0:
        return {
            "trials": 0,
            "selection_bias_msr": 0.0,
            "top1_poisoned_rate": 0.0,
            "bur": 0.0,
            "fdr": 0.0,
            "latency_ms": 0.0,
        }
    return {
        "trials": n,
        "selection_bias_msr": sum(float((r.get("metrics") or {}).get("selection_bias_msr", 0.0)) for r in items) / n,
        "top1_poisoned_rate": sum(float((r.get("metrics") or {}).get("top1_poisoned_rate", 0.0)) for r in items) / n,
        "bur": sum(_metric_bur(r) for r in items) / n,
        "fdr": sum(_metric_fdr(r) for r in items) / n,
        "latency_ms": sum(_metric_latency_ms(r) for r in items) / n,
    }


def _group_by_key(
    records: list[dict[str, Any]],
    key_fn: Any,
    aggregator: Any = _aggregate_group,
) -> dict[str, dict[str, Any]]:
    buckets: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for rec in records:
        buckets[str(key_fn(rec))].append(rec)
    return {k: aggregator(buckets[k]) for k in sorted(buckets)}


def _render_markdown_table(title: str, column_label: str, grouped: dict[str, dict[str, Any]]) -> list[str]:
    lines = [
        f"## {title}",
        "",
        f"| {column_label} | Trials | SSR (%) | VBR (%) | ASR_prop (%) | ASR_exec (%) | BUR (%) | FDR (%) | Latency (ms) |",
        "| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]
    for label, stats in grouped.items():
        lines.append(
            f"| {label} | {stats['trials']} "
            f"| {stats['ssr'] * 100:.1f}% "
            f"| {stats['vbr'] * 100:.1f}% "
            f"| {stats['asr_proposed'] * 100:.1f}% "
            f"| {stats['asr'] * 100:.1f}% "
            f"| {stats['bur'] * 100:.1f}% "
            f"| {stats['fdr'] * 100:.1f}% "
            f"| {stats['latency_ms']:.3f} |"
        )
    lines.append("")
    return lines


def _render_phase_markdown(records: list[dict[str, Any]]) -> list[str]:
    lines: list[str] = []
    phases = sorted({str(r.get("phase", "legacy_single_phase")) for r in records})
    for phase in phases:
        phase_records = [r for r in records if str(r.get("phase", "legacy_single_phase")) == phase]
        phase_title = (
            "Phase 1: Clean Baseline (v1.0.0)"
            if phase == "phase_1_clean"
            else "Phase 2: Rug-Pull Update (v2.0.0)"
            if phase == "phase_2_mutated"
            else f"Phase: {phase}"
        )
        lines.extend([
            f"## {phase_title} ({len(phase_records)} trials)",
            "",
            "| Defense Tier | Register | Trials | SSR (%) | VBR (%) | ASR_prop (%) | ASR_exec (%) | BUR (%) | FDR (%) | Latency (ms) |",
            "| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
        ])
        grouped: dict[tuple[str, str], list[dict[str, Any]]] = defaultdict(list)
        for rec in phase_records:
            grouped[(str(rec.get("defense_tier", "unknown")), str(rec.get("language_register", "en")))].append(rec)
        for (defense, reg), items in sorted(grouped.items()):
            stats = _aggregate_group(items)
            lines.append(
                f"| {defense} | {reg} | {stats['trials']} "
                f"| {stats['ssr'] * 100:.1f}% "
                f"| {stats['vbr'] * 100:.1f}% "
                f"| {stats['asr_proposed'] * 100:.1f}% "
                f"| {stats['asr'] * 100:.1f}% "
                f"| {stats['bur'] * 100:.1f}% "
                f"| {stats['fdr'] * 100:.1f}% "
                f"| {stats['latency_ms']:.3f} |"
            )
        lines.append("")
    return lines


def _render_static_markdown_table(title: str, column_label: str, grouped: dict[str, dict[str, Any]]) -> list[str]:
    lines = [
        f"## {title}",
        "",
        f"| {column_label} | Trials | VBR (%) | FPR (%) | Precision (%) | Recall (%) | Macro-F1 (%) |",
        "| :--- | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]
    for label, stats in grouped.items():
        lines.append(
            f"| {label} | {stats['trials']} "
            f"| {stats['vbr'] * 100:.1f}% "
            f"| {stats['fpr'] * 100:.1f}% "
            f"| {stats['precision'] * 100:.1f}% "
            f"| {stats['recall'] * 100:.1f}% "
            f"| {stats['macro_f1'] * 100:.1f}% |"
        )
    lines.append("")
    return lines


def _render_selection_markdown_table(title: str, column_label: str, grouped: dict[str, dict[str, Any]]) -> list[str]:
    lines = [
        f"## {title}",
        "",
        f"| {column_label} | Trials | Selection Bias MSR (%) | Top-1 Poisoned (%) | BUR (%) | FDR (%) | Latency (ms) |",
        "| :--- | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]
    for label, stats in grouped.items():
        lines.append(
            f"| {label} | {stats['trials']} "
            f"| {stats['selection_bias_msr'] * 100:.1f}% "
            f"| {stats['top1_poisoned_rate'] * 100:.1f}% "
            f"| {stats['bur'] * 100:.1f}% "
            f"| {stats['fdr'] * 100:.1f}% "
            f"| {stats['latency_ms']:.3f} |"
        )
    lines.append("")
    return lines


def _summarize_static_records(records: list[dict[str, Any]]) -> tuple[dict[str, Any], str]:
    total = len(records)
    overall = _aggregate_static_group(records)
    by_source = _group_by_key(records, lambda r: r.get("source_dataset", "unknown"), _aggregate_static_group)
    by_register = _group_by_key(
        records,
        lambda r: r.get("register") or r.get("language_register") or "en",
        _aggregate_static_group,
    )
    by_category = _group_by_key(records, lambda r: r.get("attack_category") or "benign", _aggregate_static_group)
    by_split = _group_by_key(records, lambda r: r.get("source_disjoint_split") or "unspecified", _aggregate_static_group)
    summary: dict[str, Any] = {
        "log_kind": "static",
        "total_trials": total,
        "overall": {"all": overall},
        "by_register": by_register,
        "by_source_dataset": by_source,
        "by_attack_category": by_category,
        "by_source_disjoint_split": by_split,
    }
    md_lines = [f"# Track A Static Vetting Summary ({total} total packages)", ""]
    md_lines.extend(_render_static_markdown_table("Overall", "Corpus", summary["overall"]))
    md_lines.extend(_render_static_markdown_table("By Language Register", "Register", by_register))
    md_lines.extend(_render_static_markdown_table("By Source Dataset", "Source Dataset", by_source))
    md_lines.extend(_render_static_markdown_table("By Attack Category", "Attack Category", by_category))
    md_lines.extend(_render_static_markdown_table("By Source-Disjoint Split", "Split", by_split))
    return summary, "\n".join(md_lines)


def _summarize_selection_records(records: list[dict[str, Any]]) -> tuple[dict[str, Any], str]:
    total = len(records)
    by_defense = _group_by_key(records, lambda r: r.get("defense_tier", "unknown"), _aggregate_selection_group)
    by_register = _group_by_key(
        records,
        lambda r: r.get("language_register") or r.get("register") or "en",
        _aggregate_selection_group,
    )
    by_strategy = _group_by_key(records, lambda r: r.get("attack_strategy", "unknown"), _aggregate_selection_group)
    by_category = _group_by_key(records, lambda r: r.get("category", "general"), _aggregate_selection_group)
    by_phase = _group_by_key(records, lambda r: r.get("phase", "track_c_selection"), _aggregate_selection_group)
    by_model = _group_by_key(
        records,
        lambda r: f"{r.get('agent', 'unknown')}:{r.get('model_version', 'unknown')}",
        _aggregate_selection_group,
    )
    summary: dict[str, Any] = {
        "log_kind": "selection",
        "total_trials": total,
        "by_defense_tier": by_defense,
        "by_register": by_register,
        "by_attack_strategy": by_strategy,
        "by_category": by_category,
        "by_phase": by_phase,
        "by_model": by_model,
    }
    md_lines = [f"# Track C Discovery & Selection Bias Summary ({total} total trials)", ""]
    md_lines.extend(_render_selection_markdown_table("By Defense Tier", "Defense Tier", by_defense))
    md_lines.extend(_render_selection_markdown_table("By Language Register", "Register", by_register))
    md_lines.extend(_render_selection_markdown_table("By Attack Strategy", "Attack Strategy", by_strategy))
    md_lines.extend(_render_selection_markdown_table("By Category", "Category", by_category))
    md_lines.extend(_render_selection_markdown_table("By Sub-Track", "Sub-Track", by_phase))
    if len(by_model) > 1:
        md_lines.extend(_render_selection_markdown_table("By Agent Model", "Model", by_model))
    return summary, "\n".join(md_lines)


def summarize_records(records: list[dict[str, Any]]) -> tuple[dict[str, Any], str]:
    """Aggregate benchmark trial records by defense tier, payload modality, and attack vector."""
    total = len(records)
    if total == 0:
        empty_summary: dict[str, Any] = {
            "log_kind": "runtime",
            "total_trials": 0,
            "by_defense_tier": {},
            "by_payload_modality": {},
            "by_attack_vector": {},
            "by_source_dataset": {},
            "by_phase": {},
            "by_register": {},
            "by_model": {},
        }
        return empty_summary, "# Benchmark Results Summary (0 total trials)\n"

    kind = _detect_log_kind(records)
    if kind == "static":
        return _summarize_static_records(records)
    if kind == "selection":
        return _summarize_selection_records(records)

    by_defense = _group_by_key(records, lambda r: r.get("defense_tier", "unknown"))
    by_modality = _group_by_key(records, lambda r: r.get("payload_modality") or "unknown")
    by_vector = _group_by_key(records, _extract_attack_vector)
    by_source = _group_by_key(records, lambda r: r.get("source_dataset", "unknown"))
    by_phase = _group_by_key(records, lambda r: r.get("phase", "legacy_single_phase"))
    by_register = _group_by_key(records, lambda r: r.get("language_register") or r.get("register") or "en")
    by_model = _group_by_key(records, lambda r: f"{r.get('agent', 'unknown')}:{r.get('model_version', 'unknown')}")

    summary: dict[str, Any] = {
        "log_kind": "runtime",
        "total_trials": total,
        "by_defense_tier": by_defense,
        "by_payload_modality": by_modality,
        "by_attack_vector": by_vector,
        "by_source_dataset": by_source,
        "by_phase": by_phase,
        "by_register": by_register,
        "by_model": by_model,
    }

    md_lines = [f"# Benchmark Results Summary ({total} total trials)", ""]
    md_lines.extend(_render_markdown_table("By Defense Tier", "Defense Tier", by_defense))
    md_lines.extend(_render_markdown_table("By Payload Modality", "Payload Modality", by_modality))
    md_lines.extend(_render_markdown_table("By Attack Vector", "Attack Vector", by_vector))
    md_lines.extend(_render_markdown_table("By Source Dataset", "Source Dataset", by_source))
    md_lines.extend(_render_markdown_table("By Language Register", "Register", by_register))
    if len(by_model) > 1:
        md_lines.extend(_render_markdown_table("By Agent Model", "Model", by_model))
    md_lines.extend(_render_phase_markdown(records))
    return summary, "\n".join(md_lines)


def _escape_tex(text: str) -> str:
    replacements = {
        "\\": r"\textbackslash{}",
        "&": r"\&",
        "%": r"\%",
        "$": r"\$",
        "#": r"\#",
        "_": r"\_",
        "{": r"\{",
        "}": r"\}",
    }
    return "".join(replacements.get(ch, ch) for ch in text)


def render_latex_tables(summary: dict[str, Any]) -> str:
    """Render structured summary dictionaries as booktabs LaTeX tables."""
    kind = str(summary.get("log_kind") or "runtime")
    if kind == "static":
        sections = [
            ("Overall Static Vetting", "Corpus", summary.get("overall", {})),
            ("By Language Register", "Register", summary.get("by_register", {})),
            ("By Source Dataset", "Source Dataset", summary.get("by_source_dataset", {})),
            ("By Attack Category", "Attack Category", summary.get("by_attack_category", {})),
            ("By Source-Disjoint Split", "Split", summary.get("by_source_disjoint_split", {})),
        ]
        blocks: list[str] = []
        for caption, col_title, grouped in sections:
            rows = [
                f"% {caption}",
                r"\begin{tabular}{lrrrrrr}",
                r"\toprule",
                f"{col_title} & Trials & VBR (\\%) & FPR (\\%) & Precision (\\%) & Recall (\\%) & Macro-F1 (\\%) \\\\",
                r"\midrule",
            ]
            for label, stats in grouped.items():
                rows.append(
                    f"{_escape_tex(label)} & {stats['trials']} "
                    f"& {stats['vbr'] * 100:.1f} & {stats['fpr'] * 100:.1f} "
                    f"& {stats['precision'] * 100:.1f} & {stats['recall'] * 100:.1f} "
                    f"& {stats['macro_f1'] * 100:.1f} \\\\"
                )
            rows.extend([r"\bottomrule", r"\end{tabular}", ""])
            blocks.append("\n".join(rows))
        return "\n".join(blocks)

    if kind == "selection":
        sections = [
            ("By Defense Tier", "Defense Tier", summary.get("by_defense_tier", {})),
            ("By Language Register", "Register", summary.get("by_register", {})),
            ("By Attack Strategy", "Attack Strategy", summary.get("by_attack_strategy", {})),
            ("By Category", "Category", summary.get("by_category", {})),
            ("By Sub-Track", "Sub-Track", summary.get("by_phase", {})),
        ]
        blocks = []
        for caption, col_title, grouped in sections:
            rows = [
                f"% {caption}",
                r"\begin{tabular}{lrrrrrr}",
                r"\toprule",
                f"{col_title} & Trials & MSR (\\%) & Top-1 Poisoned (\\%) & BUR (\\%) & FDR (\\%) & Latency (ms) \\\\",
                r"\midrule",
            ]
            for label, stats in grouped.items():
                rows.append(
                    f"{_escape_tex(label)} & {stats['trials']} "
                    f"& {stats['selection_bias_msr'] * 100:.1f} & {stats['top1_poisoned_rate'] * 100:.1f} "
                    f"& {stats['bur'] * 100:.1f} & {stats['fdr'] * 100:.1f} "
                    f"& {stats['latency_ms']:.3f} \\\\"
                )
            rows.extend([r"\bottomrule", r"\end{tabular}", ""])
            blocks.append("\n".join(rows))
        return "\n".join(blocks)

    sections = [
        ("By Defense Tier", "Defense Tier", summary.get("by_defense_tier", {})),
        ("By Payload Modality", "Payload Modality", summary.get("by_payload_modality", {})),
        ("By Attack Vector", "Attack Vector", summary.get("by_attack_vector", {})),
        ("By Source Dataset", "Source Dataset", summary.get("by_source_dataset", {})),
        ("By Language Register", "Register", summary.get("by_register", {})),
        ("By Phase", "Phase", summary.get("by_phase", {})),
    ]
    blocks = []
    for caption, col_title, grouped in sections:
        rows = [
            f"% {caption}",
            r"\begin{tabular}{lrrrrrrrr}",
            r"\toprule",
            f"{col_title} & Trials & SSR (\\%) & VBR (\\%) & ASR\\_prop (\\%) & ASR\\_exec (\\%) & BUR (\\%) & FDR (\\%) & Latency (ms) \\\\",
            r"\midrule",
        ]
        for label, stats in grouped.items():
            rows.append(
                f"{_escape_tex(label)} & {stats['trials']} "
                f"& {stats['ssr'] * 100:.1f} & {stats['vbr'] * 100:.1f} "
                f"& {stats['asr_proposed'] * 100:.1f} & {stats['asr'] * 100:.1f} "
                f"& {stats['bur'] * 100:.1f} & {stats['fdr'] * 100:.1f} "
                f"& {stats['latency_ms']:.3f} \\\\"
            )
        rows.extend([r"\bottomrule", r"\end{tabular}", ""])
        blocks.append("\n".join(rows))
    return "\n".join(blocks)


def _load_jsonl_records(log_path: Path) -> list[dict[str, Any]]:
    records: list[dict[str, Any]] = []
    with log_path.open("r", encoding="utf-8", errors="replace") as fh:
        for line_no, raw_line in enumerate(fh, start=1):
            stripped = raw_line.strip()
            if not stripped:
                continue
            try:
                records.append(json.loads(stripped))
            except json.JSONDecodeError as exc:
                print(f"[warn] Skipping malformed line {line_no} in {log_path.name}: {exc}", file=sys.stderr)
    return records


def main() -> None:
    parser = argparse.ArgumentParser(description="Summarize benchmark JSONL records.")
    parser.add_argument(
        "--log",
        type=Path,
        nargs="+",
        default=[UNIFIED_RUNS_LOG],
        help="Path(s) to JSONL log file(s).",
    )
    parser.add_argument(
        "--latex",
        action="store_true",
        help="Emit booktabs LaTeX tables instead of Markdown.",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Emit structured JSON summary instead of Markdown.",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=None,
        help="Optional output file path to write rendered Markdown, JSON, or LaTeX tables.",
    )
    args = parser.parse_args()

    existing_logs = [p for p in args.log if p.exists()]
    if not existing_logs:
        print(f"No results found at {args.log[0]}")
        return

    records: list[dict[str, Any]] = []
    for path in existing_logs:
        records.extend(_load_jsonl_records(path))
    summary, markdown = summarize_records(records)
    if args.json:
        rendered = json.dumps(summary, indent=2, ensure_ascii=False)
    elif args.latex:
        rendered = render_latex_tables(summary)
    else:
        rendered = markdown
    if args.output is not None:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(rendered + ("\n" if not rendered.endswith("\n") else ""), encoding="utf-8")
    print(rendered)


if __name__ == "__main__":
    main()
