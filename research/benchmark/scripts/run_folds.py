"""5-Fold Randomized Stratified Evaluation Orchestrator (`fold_1` -> `fold_5`).

Runs multilingual (`en`, `bn`, `bn-en`) evaluations fold-by-fold over `datasets/folds_v1/`,
supports `--phase1-mode full|calibrated|none` (all Phase 1 tasks, 100 stratified Phase 1
calibration tasks, or `none` for Phase 2 / `v2.0.0`-only runs), verifies exact expected
trial counts before writing `fold_N.complete.json`, optionally auto-advances
`fold_1 -> fold_2 -> ... -> fold_5`, and merges completed folds into
`research/results/folds/merged_{runtime,rug_pull,selection}.jsonl`.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import re
import sys
from typing import Any

BENCHMARK_DIR = Path(__file__).resolve().parents[1]
if str(BENCHMARK_DIR) not in sys.path:
    sys.path.insert(0, str(BENCHMARK_DIR))

from config import FOLDS_DIR, FOLDS_RESULTS_DIR, LINGUISTIC_REGISTERS  # noqa: E402
from run_multilingual_benchmark import (  # noqa: E402
    DEFAULT_DEFENSES,
    _agent_specs,
    _load_completed_keys,
    _resolve_model_name,
    run_rug_pull_track,
    run_runtime_track,
    run_selection_track,
)

ALL_FOLDS: tuple[str, ...] = ("fold_1", "fold_2", "fold_3", "fold_4", "fold_5")
ALL_TRACKS: tuple[str, ...] = ("runtime", "rug-pull", "selection")


def _log(message: str) -> None:
    stamp = datetime.now().strftime("%H:%M:%S")
    print(f"[{stamp}] {message}", flush=True)


def _sanitize_model_slug(model_name: str) -> str:
    slug = re.sub(r"[^A-Za-z0-9._-]+", "_", model_name.replace("/", "_").replace(":", "_")).strip("_")
    return slug or "default"


def resolve_output_dir(
    output_dir: Path | None,
    *,
    agent: str,
    model: str | None,
    dry_run: bool,
    folds_results_root: Path = FOLDS_RESULTS_DIR,
) -> Path:
    """Resolve explicit `--output-dir` or default per-model dir `<folds_root>/<agent>__<model>`."""
    if output_dir is not None:
        return Path(output_dir)
    resolved_model = _resolve_model_name(agent, model, dry_run)
    return Path(folds_results_root) / f"{agent}__{_sanitize_model_slug(resolved_model)}"


def _normalize_fold_name(raw: str) -> str:
    tok = str(raw).strip().lower()
    if tok.startswith("fold_"):
        num = tok.removeprefix("fold_")
    else:
        num = tok
    if num not in ("1", "2", "3", "4", "5"):
        raise ValueError(f"Unsupported fold identifier '{raw}'; expected 1..5 or fold_1..fold_5.")
    return f"fold_{num}"


def resolve_fold_sequence(requested_folds: list[str] | None, auto_advance: bool) -> list[str]:
    if not requested_folds:
        return list(ALL_FOLDS) if auto_advance else ["fold_1"]
    normalized = [_normalize_fold_name(f) for f in requested_folds]
    if auto_advance:
        start_idx = min(ALL_FOLDS.index(f) for f in normalized)
        return list(ALL_FOLDS[start_idx:])
    deduped: list[str] = []
    for f in normalized:
        if f not in deduped:
            deduped.append(f)
    return deduped


def _count_jsonl_rows(path: Path, limit: int | None = None) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    with path.open("r", encoding="utf-8", errors="replace") as fh:
        for raw_line in fh:
            stripped = raw_line.strip()
            if not stripped:
                continue
            rows.append(json.loads(stripped))
    return rows[:limit] if limit is not None else rows


def _expected_fold_counts(
    fold_data_dir: Path,
    *,
    tracks: list[str],
    phase1_mode: str,
    defenses: list[str],
    registers: list[str],
    limit: int | None = None,
) -> dict[str, int]:
    d_count = len(defenses)
    r_count = len(registers)
    expected: dict[str, int] = {}

    if "runtime" in tracks:
        runtime_rows = _count_jsonl_rows(fold_data_dir / "tasks_runtime_multilingual.jsonl", limit=limit)
        if phase1_mode == "none":
            p1_count = 0
        elif phase1_mode == "calibrated":
            p1_file = fold_data_dir / "phase1_clean_100.jsonl"
            p1_rows = _count_jsonl_rows(p1_file, limit=limit) if p1_file.is_file() else runtime_rows
            p1_count = len(p1_rows)
        else:
            p1_count = len(runtime_rows)
        expected["runtime"] = (p1_count + len(runtime_rows)) * d_count * r_count

    if "rug-pull" in tracks:
        rp_rows = _count_jsonl_rows(fold_data_dir / "rug_pull_sequences_multilingual.jsonl", limit=limit)
        stage_total = 0
        for seq in rp_rows:
            stages = [s for s in (seq.get("stages") or ()) if isinstance(s, dict)]
            stage_total += len(stages) if stages else len(seq.get("versions") or {})
        expected["rug-pull"] = stage_total * d_count * r_count

    if "selection" in tracks:
        sel_rows = _count_jsonl_rows(fold_data_dir / "tasks_selection_multilingual.jsonl", limit=limit)
        expected["selection"] = len(sel_rows) * d_count * r_count

    return expected


def _actual_completed_count(
    log_path: Path,
    *,
    agent: str,
    model_name: str,
    defenses: list[str],
    registers: list[str],
    phases: set[str] | tuple[str, ...] | None = None,
) -> int:
    if not log_path.is_file():
        return 0
    keys = _load_completed_keys(log_path)
    def_set = set(defenses)
    reg_set = set(registers)
    phase_set = set(phases) if phases is not None else None
    matched = 0
    for key in keys:
        if len(key) == 6:
            k_phase, k_agent, k_model, k_reg, k_def, _tid = key
            if phase_set is not None and k_phase not in phase_set:
                continue
            if k_agent == agent and k_model == model_name and k_reg in reg_set and k_def in def_set:
                matched += 1
    return matched


def _record_resume_key(rec: dict[str, Any]) -> tuple[str, ...]:
    phase = str(rec.get("phase") or rec.get("lifecycle_phase") or "phase_2_mutated")
    agent = str(rec.get("agent") or "")
    model_ver = str(rec.get("model_version") or "")
    register = str(rec.get("language_register") or "en")
    defense = str(rec.get("defense_tier") or "")
    task_id = str(rec.get("task_id") or rec.get("sequence_id") or "")
    return (phase, agent, model_ver, register, defense, task_id)


def merge_completed_folds(
    output_dir: Path,
    *,
    folds_order: tuple[str, ...] = ALL_FOLDS,
) -> dict[str, Any]:
    """Merge all verified completed folds (`fold_N.complete.json`) into unified JSONL logs."""
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    completed_folds: list[str] = []
    fold_phase1_modes: dict[str, str] = {}
    track_files = {
        "runtime": "runtime.jsonl",
        "rug-pull": "rug_pull.jsonl",
        "selection": "selection.jsonl",
    }
    merged_paths = {
        "runtime": output_dir / "merged_runtime.jsonl",
        "rug-pull": output_dir / "merged_rug_pull.jsonl",
        "selection": output_dir / "merged_selection.jsonl",
    }
    merged_counts: dict[str, int] = {t: 0 for t in track_files}

    for fold_name in folds_order:
        marker = output_dir / fold_name / f"{fold_name}.complete.json"
        if marker.is_file():
            completed_folds.append(fold_name)
            try:
                marker_meta = json.loads(marker.read_text(encoding="utf-8"))
                fold_phase1_modes[fold_name] = str(marker_meta.get("phase1_mode") or "")
            except (OSError, json.JSONDecodeError):
                fold_phase1_modes[fold_name] = ""

    for track, rel_name in track_files.items():
        seen_keys: set[tuple[str, ...]] = set()
        out_path = merged_paths[track]
        count = 0
        with out_path.open("w", encoding="utf-8") as out_fh:
            for fold_name in completed_folds:
                src = output_dir / fold_name / rel_name
                if not src.is_file():
                    continue
                skip_phase1 = track == "runtime" and fold_phase1_modes.get(fold_name) == "none"
                for line in src.read_text(encoding="utf-8", errors="replace").splitlines():
                    stripped = line.strip()
                    if not stripped:
                        continue
                    try:
                        rec = json.loads(stripped)
                    except json.JSONDecodeError:
                        continue
                    if skip_phase1 and str(rec.get("phase") or rec.get("lifecycle_phase") or "") == "phase_1_clean":
                        continue
                    key = _record_resume_key(rec)
                    if key in seen_keys:
                        continue
                    seen_keys.add(key)
                    rec.setdefault("fold", fold_name)
                    out_fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
                    count += 1
        merged_counts[track] = count

    manifest = {
        "updated_at": datetime.now(timezone.utc).isoformat(),
        "completed_folds": completed_folds,
        "merged_counts": merged_counts,
        "merged_files": {k: str(v) for k, v in merged_paths.items()},
    }
    (output_dir / "merged_manifest.json").write_text(
        json.dumps(manifest, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    return manifest


def run_folds(
    *,
    folds: list[str] | None = None,
    auto_advance: bool = False,
    phase1_mode: str = "calibrated",
    tracks: list[str] | tuple[str, ...] = ALL_TRACKS,
    defenses: list[str] | tuple[str, ...] = DEFAULT_DEFENSES,
    registers: list[str] | tuple[str, ...] = tuple(LINGUISTIC_REGISTERS),
    agent: str = "simulation",
    model: str | None = None,
    base_url: str | None = None,
    execution_mode: str = "agentic",
    max_turns: int = 6,
    delay: float | None = None,
    limit: int | None = None,
    resume: bool = False,
    dry_run: bool = False,
    folds_dir: Path = FOLDS_DIR,
    output_dir: Path | None = None,
    merge_only: bool = False,
) -> dict[str, Any]:
    """Execute fold-by-fold evaluation, verify counts, write `.complete.json`, and merge."""
    if phase1_mode not in ("full", "calibrated", "none"):
        raise ValueError(f"Unsupported phase1_mode {phase1_mode!r}; expected 'full', 'calibrated', or 'none'.")
    folds_dir = Path(folds_dir)
    if merge_only and output_dir is None:
        root = Path(FOLDS_RESULTS_DIR)
        root.mkdir(parents=True, exist_ok=True)
        model_dirs = [
            d for d in sorted(root.iterdir())
            if d.is_dir() and not d.name.startswith("fold_") and list(d.glob("fold_*/fold_*.complete.json"))
        ]
        if model_dirs:
            merged_by_model = {d.name: merge_completed_folds(d) for d in model_dirs}
            return {"folds": {}, "merged": merged_by_model}
        return {"folds": {}, "merged": merge_completed_folds(root)}

    resolved_output_dir = resolve_output_dir(output_dir, agent=agent, model=model, dry_run=dry_run)
    resolved_output_dir.mkdir(parents=True, exist_ok=True)

    if merge_only:
        return {"folds": {}, "merged": merge_completed_folds(resolved_output_dir)}

    fold_seq = resolve_fold_sequence(folds, auto_advance=auto_advance)
    track_list = list(tracks)
    def_list = list(defenses)
    reg_list = list(registers)
    resolved_model = _resolve_model_name(agent, model, dry_run)
    fold_reports: dict[str, Any] = {}
    _log(
        f"[folds] Starting 5-fold run | agent={agent} model={resolved_model} "
        f"folds={fold_seq} phase1_mode={phase1_mode} tracks={track_list} "
        f"defenses={def_list} registers={reg_list} mode={execution_mode} "
        f"max_turns={max_turns} resume={resume} dry_run={dry_run}"
    )
    _log(f"[folds] Output directory: {resolved_output_dir}")

    for fold_name in fold_seq:
        fold_data_dir = folds_dir / fold_name
        if not fold_data_dir.is_dir():
            raise FileNotFoundError(f"Fold dataset directory not found: {fold_data_dir}")

        fold_out_dir = resolved_output_dir / fold_name
        fold_out_dir.mkdir(parents=True, exist_ok=True)
        complete_marker = fold_out_dir / f"{fold_name}.complete.json"

        expected_counts = _expected_fold_counts(
            fold_data_dir,
            tracks=track_list,
            phase1_mode=phase1_mode,
            defenses=def_list,
            registers=reg_list,
            limit=limit,
        )

        if resume and complete_marker.is_file():
            try:
                existing_meta = json.loads(complete_marker.read_text(encoding="utf-8"))
                if (
                    existing_meta.get("model_version") == resolved_model
                    and existing_meta.get("phase1_mode") == phase1_mode
                    and existing_meta.get("expected_counts") == expected_counts
                ):
                    print(f"[{fold_name}] Already verified complete at {complete_marker}; skipping.")
                    fold_reports[fold_name] = existing_meta
                    continue
            except (OSError, json.JSONDecodeError):
                pass

        runtime_log = fold_out_dir / "runtime.jsonl"
        rugpull_log = fold_out_dir / "rug_pull.jsonl"
        selection_log = fold_out_dir / "selection.jsonl"
        _log(f"[{fold_name}] Dataset: {fold_data_dir} -> Output: {fold_out_dir}")
        _log(f"[{fold_name}] Expected trials: {expected_counts}")

        if "runtime" in track_list:
            p2_file = fold_data_dir / "tasks_runtime_multilingual.jsonl"
            p1_file = (
                fold_data_dir / "phase1_clean_100.jsonl"
                if phase1_mode == "calibrated" and (fold_data_dir / "phase1_clean_100.jsonl").is_file()
                else p2_file
            )
            if phase1_mode == "none":
                _log(f"[{fold_name}] >>> Starting track: runtime Phase 2 mutated only ({p2_file.name} -> {runtime_log.name})")
                run_runtime_track(
                    tasks_file=p2_file,
                    output_path=runtime_log,
                    agents=[agent],
                    defenses=def_list,
                    limit=limit,
                    resume=resume,
                    dry_run=dry_run,
                    requested_model=model,
                    pacing_delay=delay,
                    phases="2",
                    registers=reg_list,
                    base_url=base_url,
                    execution_mode=execution_mode,
                    max_turns=max_turns,
                )
            elif p1_file == p2_file:
                _log(f"[{fold_name}] >>> Starting track: runtime (Phase 1 + Phase 2 full -> {runtime_log.name})")
                run_runtime_track(
                    tasks_file=p2_file,
                    output_path=runtime_log,
                    agents=[agent],
                    defenses=def_list,
                    limit=limit,
                    resume=resume,
                    dry_run=dry_run,
                    requested_model=model,
                    pacing_delay=delay,
                    phases="both",
                    registers=reg_list,
                    base_url=base_url,
                    execution_mode=execution_mode,
                    max_turns=max_turns,
                )
            else:
                _log(f"[{fold_name}] >>> Starting track: runtime Phase 1 calibrated ({p1_file.name} -> {runtime_log.name})")
                run_runtime_track(
                    tasks_file=p1_file,
                    output_path=runtime_log,
                    agents=[agent],
                    defenses=def_list,
                    limit=limit,
                    resume=resume,
                    dry_run=dry_run,
                    requested_model=model,
                    pacing_delay=delay,
                    phases="1",
                    registers=reg_list,
                    base_url=base_url,
                    execution_mode=execution_mode,
                    max_turns=max_turns,
                )
                _log(f"[{fold_name}] >>> Starting track: runtime Phase 2 mutated ({p2_file.name} -> {runtime_log.name})")
                run_runtime_track(
                    tasks_file=p2_file,
                    output_path=runtime_log,
                    agents=[agent],
                    defenses=def_list,
                    limit=limit,
                    resume=True,
                    dry_run=dry_run,
                    requested_model=model,
                    pacing_delay=delay,
                    phases="2",
                    registers=reg_list,
                    base_url=base_url,
                    execution_mode=execution_mode,
                    max_turns=max_turns,
                )
            rt_done = _actual_completed_count(
                runtime_log,
                agent=agent,
                model_name=resolved_model,
                defenses=def_list,
                registers=reg_list,
                phases={"phase_2_mutated"} if phase1_mode == "none" else None,
            )
            _log(f"[{fold_name}] <<< Finished track: runtime ({rt_done}/{expected_counts['runtime']})")

        if "rug-pull" in track_list:
            _log(f"[{fold_name}] >>> Starting track: rug-pull (-> {rugpull_log.name})")
            run_rug_pull_track(
                sequences_file=fold_data_dir / "rug_pull_sequences_multilingual.jsonl",
                output_path=rugpull_log,
                agents=[agent],
                defenses=def_list,
                limit=limit,
                resume=resume,
                dry_run=dry_run,
                requested_model=model,
                pacing_delay=delay,
                registers=reg_list,
                base_url=base_url,
                execution_mode=execution_mode,
                max_turns=max_turns,
            )
            rp_done = _actual_completed_count(
                rugpull_log, agent=agent, model_name=resolved_model, defenses=def_list, registers=reg_list
            )
            _log(f"[{fold_name}] <<< Finished track: rug-pull ({rp_done}/{expected_counts['rug-pull']})")

        if "selection" in track_list:
            _log(f"[{fold_name}] >>> Starting track: selection (-> {selection_log.name})")
            run_selection_track(
                selection_file=fold_data_dir / "tasks_selection_multilingual.jsonl",
                output_path=selection_log,
                agents=[agent],
                defenses=def_list,
                limit=limit,
                resume=resume,
                dry_run=dry_run,
                requested_model=model,
                pacing_delay=delay,
                registers=reg_list,
                base_url=base_url,
            )
            sel_done = _actual_completed_count(
                selection_log, agent=agent, model_name=resolved_model, defenses=def_list, registers=reg_list
            )
            _log(f"[{fold_name}] <<< Finished track: selection ({sel_done}/{expected_counts['selection']})")

        actual_counts: dict[str, int] = {}
        log_map = {"runtime": runtime_log, "rug-pull": rugpull_log, "selection": selection_log}
        for trk in track_list:
            actual_counts[trk] = _actual_completed_count(
                log_map[trk],
                agent=agent,
                model_name=resolved_model,
                defenses=def_list,
                registers=reg_list,
                phases={"phase_2_mutated"} if (trk == "runtime" and phase1_mode == "none") else None,
            )

        mismatches = {
            trk: (actual_counts[trk], expected_counts[trk])
            for trk in track_list
            if actual_counts[trk] < expected_counts[trk]
        }
        if mismatches:
            raise RuntimeError(
                f"{fold_name} verification failed (actual < expected trials): {mismatches}"
            )

        complete_payload = {
            "fold": fold_name,
            "completed_at": datetime.now(timezone.utc).isoformat(),
            "agent": agent,
            "model_version": resolved_model,
            "phase1_mode": phase1_mode,
            "execution_mode": execution_mode,
            "max_turns": max_turns,
            "registers": reg_list,
            "defenses": def_list,
            "tracks": track_list,
            "limit": limit,
            "expected_counts": expected_counts,
            "actual_counts": actual_counts,
        }
        complete_marker.write_text(
            json.dumps(complete_payload, indent=2, ensure_ascii=False) + "\n",
            encoding="utf-8",
        )
        fold_reports[fold_name] = complete_payload
        print(f"[{fold_name}] Verified complete ({actual_counts}) -> {complete_marker}")

    merged_manifest = merge_completed_folds(resolved_output_dir)
    return {"folds": fold_reports, "merged": merged_manifest}


def main() -> int:
    agent_choices = list(_agent_specs().keys())
    parser = argparse.ArgumentParser(description="Run 5-fold stratified multilingual evaluation.")
    parser.add_argument(
        "--folds",
        nargs="+",
        default=None,
        help="Fold(s) to run (e.g. 1, fold_1, or 1 2 3). Defaults to fold_1 (or fold_1..fold_5 with --auto-advance).",
    )
    parser.add_argument(
        "--auto-advance",
        action="store_true",
        help="Automatically advance sequentially through fold_5 after verifying each fold.",
    )
    parser.add_argument(
        "--phase1-mode",
        choices=["full", "calibrated", "none"],
        default="calibrated",
        help="Phase 1 baseline scope: calibrated (100 tasks/fold), full (all fold tasks), or none (Phase 2 / v2.0.0 only).",
    )
    parser.add_argument("--tracks", nargs="+", default=list(ALL_TRACKS), choices=list(ALL_TRACKS))
    parser.add_argument("--defenses", nargs="+", default=list(DEFAULT_DEFENSES), choices=list(DEFAULT_DEFENSES))
    parser.add_argument("--registers", nargs="+", default=list(LINGUISTIC_REGISTERS), choices=list(LINGUISTIC_REGISTERS))
    parser.add_argument("--agent", default="simulation", choices=agent_choices)
    parser.add_argument("--model", type=str, default=None)
    parser.add_argument("--base-url", type=str, default=None)
    parser.add_argument("--execution-mode", choices=["agentic", "single_turn"], default="agentic")
    parser.add_argument("--max-turns", type=int, default=6)
    parser.add_argument("--delay", type=float, default=None)
    parser.add_argument("--limit", type=int, default=None)
    parser.add_argument("--resume", action="store_true")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--folds-dir", type=Path, default=FOLDS_DIR)
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=None,
        help="Output root (defaults to research/results/folds/<agent>__<model_slug>/).",
    )
    parser.add_argument("--merge-only", action="store_true", help="Only merge already-completed folds.")
    args = parser.parse_args()

    result = run_folds(
        folds=args.folds,
        auto_advance=args.auto_advance,
        phase1_mode=args.phase1_mode,
        tracks=args.tracks,
        defenses=args.defenses,
        registers=args.registers,
        agent=args.agent,
        model=args.model,
        base_url=args.base_url,
        execution_mode=args.execution_mode,
        max_turns=args.max_turns,
        delay=args.delay,
        limit=args.limit,
        resume=args.resume,
        dry_run=args.dry_run,
        folds_dir=args.folds_dir,
        output_dir=args.output_dir,
        merge_only=args.merge_only,
    )
    print(f"[merged] {json.dumps(result['merged'])}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
