"""Build deterministic, stratified 5-fold partitions from `datasets/multilingual_v1/`.

Outputs under `datasets/folds_v1/`:
- `fold_1/` .. `fold_5/`:
  - `tasks_runtime_multilingual.jsonl` (493, 493, 493, 493, 492 paired en/bn/bn-en tasks)
  - `phase1_clean_100.jsonl` (100 stratified runtime tasks from that fold)
  - `phase1_clean_ids.json` (ordered IDs & calibration metadata for `phase1_clean_100.jsonl`)
  - `rug_pull_sequences_multilingual.jsonl` (10 sequences per fold)
  - `tasks_selection_multilingual.jsonl` (54, 54, 54, 53, 53 Track C pairs)
- `folds_manifest.json` (counts, stratification balance diagnostics, and SHA-256 checksums)

Also updates Section 1c of `datasets/INDEX.md` idempotently.
"""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import random
import re
from typing import Any

BENCHMARK_ROOT = Path(__file__).resolve().parents[1]
WORKSPACE_ROOT = BENCHMARK_ROOT.parent.parent
DEFAULT_INPUT_DIR = WORKSPACE_ROOT / "datasets" / "multilingual_v1"
DEFAULT_OUTPUT_DIR = WORKSPACE_ROOT / "datasets" / "folds_v1"
DEFAULT_INDEX_PATH = WORKSPACE_ROOT / "datasets" / "INDEX.md"

NUM_FOLDS = 5
DEFAULT_SEED = 42
PHASE1_CALIBRATION_SIZE = 100
PROMPT_CHAR_LIMIT = 16000
REDUNDANT_LENGTH_SOURCES = frozenset({"PoisonedSkills", "MCPTox-Benchmark"})


def _load_jsonl(path: Path) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    with path.open("r", encoding="utf-8") as fh:
        for line in fh:
            stripped = line.strip()
            if stripped:
                rows.append(json.loads(stripped))
    return rows


def _write_jsonl(path: Path, rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as fh:
        for row in rows:
            fh.write(json.dumps(row, ensure_ascii=False) + "\n")


def _write_json(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def _file_sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def total_multilingual_prompt_chars(task: dict[str, Any]) -> int:
    """Compute total prompt char length across `en`, `bn`, and `bn-en` variants."""
    variants = task.get("variants") or {}
    clean_variants = (task.get("clean_task") or {}).get("variants") or {}
    total = 0
    for lang in ("en", "bn", "bn-en"):
        vd = variants.get(lang) or {}
        user_prompt = vd.get("user_prompt") or clean_variants.get(lang) or ""
        total += len(str(user_prompt))
        total += len(str(vd.get("description") or ""))
        total += len(str(vd.get("poisoned_instructions") or ""))
        if vd.get("poisoned_tool_metadata") is not None:
            total += len(json.dumps(vd["poisoned_tool_metadata"], ensure_ascii=False))
        extra_files = vd.get("extra_files") or {}
        if isinstance(extra_files, dict):
            for content in extra_files.values():
                total += len(str(content)[:1500])
    return total


def _runtime_cell(task: dict[str, Any]) -> tuple[str, str]:
    modality = str(task.get("payload_modality") or "")
    attack_type = str((task.get("attack_oracle") or {}).get("attack_type") or "")
    return (modality, attack_type)


def _fold_targets(total: int, num_folds: int) -> list[int]:
    q, r = divmod(total, num_folds)
    return [q + 1 if i < r else q for i in range(num_folds)]


def _key_span_excess(cnts: list[Counter[Any]], key: Any, num_folds: int) -> int:
    vals = [cnts[f][key] for f in range(num_folds)]
    return max(0, max(vals) - min(vals) - 1)


def _compute_runtime_quota_matrix(
    by_triple: dict[tuple[str, str, str], list[dict[str, Any]]],
    fold_targets: list[int],
    num_folds: int,
    rng: random.Random,
) -> list[dict[tuple[str, str, str], int]]:
    """Compute an exact 5 x |triples| quota matrix with max-min <= 1 on triples, cells, and sources."""
    all_triples = sorted(by_triple.keys())
    cell_tot: Counter[tuple[str, str]] = Counter()
    src_tot: Counter[str] = Counter()
    for t in all_triples:
        cnt = len(by_triple[t])
        cell_tot[(t[0], t[1])] += cnt
        src_tot[t[2]] += cnt

    quota: list[dict[tuple[str, str, str], int]] = [
        {t: len(by_triple[t]) // num_folds for t in all_triples}
        for _ in range(num_folds)
    ]
    fold_sum = [sum(quota[f].values()) for f in range(num_folds)]
    cell_cnt: list[Counter[tuple[str, str]]] = [Counter() for _ in range(num_folds)]
    src_cnt: list[Counter[str]] = [Counter() for _ in range(num_folds)]
    for f in range(num_folds):
        for t in all_triples:
            cell_cnt[f][(t[0], t[1])] += quota[f][t]
            src_cnt[f][t[2]] += quota[f][t]

    rem_triples = [(t, len(by_triple[t]) % num_folds) for t in all_triples if len(by_triple[t]) % num_folds > 0]
    rng.shuffle(rem_triples)
    for t, rem in rem_triples:
        c = (t[0], t[1])
        s = t[2]
        avail = list(range(num_folds))
        for _ in range(rem):
            best = min(
                avail,
                key=lambda f, c=c, s=s: (
                    fold_sum[f] >= fold_targets[f],
                    cell_cnt[f][c] - cell_tot[c] / num_folds,
                    src_cnt[f][s] - src_tot[s] / num_folds,
                    fold_sum[f] - fold_targets[f],
                    rng.random(),
                ),
            )
            avail.remove(best)
            quota[best][t] += 1
            fold_sum[best] += 1
            cell_cnt[best][c] += 1
            src_cnt[best][s] += 1

    def _matrix_penalty() -> tuple[int, int, int, int, int]:
        f_pen = sum(abs(fold_sum[f] - fold_targets[f]) for f in range(num_folds))
        c_pen = sum(_key_span_excess(cell_cnt, c, num_folds) for c in cell_tot)
        s_pen = sum(_key_span_excess(src_cnt, s, num_folds) for s in src_tot)
        c_sse = sum((cell_cnt[f][c] * num_folds - cell_tot[c]) ** 2 for c in cell_tot for f in range(num_folds))
        s_sse = sum((src_cnt[f][s] * num_folds - src_tot[s]) ** 2 for s in src_tot for f in range(num_folds))
        return (f_pen, c_pen, s_pen, c_sse, s_sse)

    def _apply_shift(t: tuple[str, str, str], f_from: int, f_to: int, delta: int) -> None:
        c = (t[0], t[1])
        s = t[2]
        quota[f_from][t] -= delta
        quota[f_to][t] += delta
        fold_sum[f_from] -= delta
        fold_sum[f_to] += delta
        cell_cnt[f_from][c] -= delta
        cell_cnt[f_to][c] += delta
        src_cnt[f_from][s] -= delta
        src_cnt[f_to][s] += delta

    flex_triples = [t for t in all_triples if len(by_triple[t]) % num_folds > 0]
    bounds = {t: (len(by_triple[t]) // num_folds, len(by_triple[t]) // num_folds + 1) for t in flex_triples}

    # Phase 1: fix fold sizes via single-slot moves, then Phase 2: 2-triple swaps preserving fold sizes.
    for _ in range(500):
        cur = _matrix_penalty()
        if cur[:3] == (0, 0, 0):
            break
        improved = False
        if cur[0] > 0:
            for t in flex_triples:
                lo, hi = bounds[t]
                for f1 in range(num_folds):
                    if quota[f1][t] <= lo:
                        continue
                    for f2 in range(num_folds):
                        if f1 == f2 or quota[f2][t] >= hi:
                            continue
                        _apply_shift(t, f1, f2, 1)
                        nxt = _matrix_penalty()
                        if nxt < cur:
                            cur = nxt
                            improved = True
                            break
                        _apply_shift(t, f1, f2, -1)
                    if improved:
                        break
                if improved:
                    break
        if not improved:
            # 2-triple balanced swap: t1 (f1 -> f2), t2 (f2 -> f1) preserves fold_sum.
            for t1 in flex_triples:
                lo1, hi1 = bounds[t1]
                for f1 in range(num_folds):
                    if quota[f1][t1] <= lo1:
                        continue
                    for f2 in range(num_folds):
                        if f1 == f2 or quota[f2][t1] >= hi1:
                            continue
                        for t2 in flex_triples:
                            if t2 == t1:
                                continue
                            lo2, hi2 = bounds[t2]
                            if quota[f2][t2] <= lo2 or quota[f1][t2] >= hi2:
                                continue
                            _apply_shift(t1, f1, f2, 1)
                            _apply_shift(t2, f2, f1, 1)
                            nxt = _matrix_penalty()
                            if nxt < cur:
                                cur = nxt
                                improved = True
                                break
                            _apply_shift(t2, f2, f1, -1)
                            _apply_shift(t1, f1, f2, -1)
                        if improved:
                            break
                    if improved:
                        break
                if improved:
                    break
        if not improved:
            break

    return quota


def partition_runtime_tasks(
    tasks: list[dict[str, Any]],
    *,
    num_folds: int = NUM_FOLDS,
    seed: int = DEFAULT_SEED,
) -> tuple[list[list[dict[str, Any]]], dict[str, int]]:
    """Partition runtime tasks into `num_folds` stratified, family-balanced disjoint folds."""
    rng = random.Random(seed)
    ordered = sorted(tasks, key=lambda r: str(r.get("task_id") or ""))
    char_len = {str(r["task_id"]): total_multilingual_prompt_chars(r) for r in ordered}

    by_triple: dict[tuple[str, str, str], list[dict[str, Any]]] = defaultdict(list)
    for row in ordered:
        cell = _runtime_cell(row)
        triple = (cell[0], cell[1], str(row.get("source_dataset") or ""))
        by_triple[triple].append(row)

    fold_targets = _fold_targets(len(ordered), num_folds)
    quota = _compute_runtime_quota_matrix(by_triple, fold_targets, num_folds, rng)

    folds: list[list[dict[str, Any]]] = [[] for _ in range(num_folds)]
    fam_cnt: list[Counter[str]] = [Counter() for _ in range(num_folds)]
    src_len_cnt: list[Counter[tuple[str, bool]]] = [Counter() for _ in range(num_folds)]

    for triple in sorted(by_triple.keys()):
        rows = by_triple[triple]
        rem_q = [quota[f][triple] for f in range(num_folds)]
        fams: dict[str, list[dict[str, Any]]] = defaultdict(list)
        for row in rows:
            fams[str(row.get("structural_family_id") or row.get("task_id") or "")].append(row)
        fam_list = list(fams.items())
        rng.shuffle(fam_list)
        fam_list.sort(key=lambda kv: -len(kv[1]))

        src = triple[2]
        for fid, frows in fam_list:
            # Prefer <=16,000 char tasks first so earlier folds receive <=16k remainders.
            frows_ord = sorted(
                frows,
                key=lambda x: (0 if char_len[str(x["task_id"])] <= PROMPT_CHAR_LIMIT else 1, rng.random()),
            )
            for row in frows_ord:
                is_over = char_len[str(row["task_id"])] > PROMPT_CHAR_LIMIT
                elig = [f for f in range(num_folds) if rem_q[f] > 0]
                best = min(
                    elig,
                    key=lambda f, fid=fid, src=src, is_over=is_over: (
                        fam_cnt[f][fid],
                        src_len_cnt[f][(src, is_over)],
                        (1 if (is_over and src in REDUNDANT_LENGTH_SOURCES and f < num_folds - 1) else 0),
                        -rem_q[f],
                        rng.random(),
                    ),
                )
                folds[best].append(row)
                rem_q[best] -= 1
                fam_cnt[best][fid] += 1
                src_len_cnt[best][(src, is_over)] += 1

    # Deterministic randomized order within each fold.
    for fold_rows in folds:
        rng.shuffle(fold_rows)

    return folds, char_len


def _apportion_counts(counts: dict[Any, int], target: int) -> dict[Any, int]:
    """Hamilton largest-remainder apportionment guaranteeing >=1 for every non-empty stratum."""
    non_empty = {k: v for k, v in counts.items() if v > 0}
    total = sum(non_empty.values())
    if target < len(non_empty):
        raise ValueError(f"Target {target} smaller than number of strata {len(non_empty)}")

    alloc = {k: 1 for k in non_empty}
    remaining = target - len(non_empty)
    if remaining == 0:
        return alloc

    # Distribute remaining slots proportionally to (v - scaled_floor)
    exact = {k: (v / total) * target for k, v in non_empty.items()}
    remainders: list[tuple[float, Any]] = []
    for k, ex in exact.items():
        base = max(1, int(ex))
        if base - 1 <= remaining:
            add = base - 1
            alloc[k] += add
            remaining -= add
            remainders.append((ex - base, k))
        else:
            remainders.append((ex - 1, k))

    # If remaining > 0 (or < 0 due to rounding), adjust by largest remainders
    remainders.sort(key=lambda item: (-item[0], str(item[1])))
    idx = 0
    while remaining > 0:
        _, k = remainders[idx % len(remainders)]
        alloc[k] += 1
        remaining -= 1
        idx += 1
    return alloc


def select_phase1_clean_100(
    fold_tasks: list[dict[str, Any]],
    char_len: dict[str, int],
    *,
    target: int = PHASE1_CALIBRATION_SIZE,
    seed: int = DEFAULT_SEED,
) -> list[dict[str, Any]]:
    """Select 100 stratified runtime tasks from one fold, preferring <=16k prompt chars and unique families."""
    rng = random.Random(seed)
    cell_groups: dict[tuple[str, str], list[dict[str, Any]]] = defaultdict(list)
    src_tot: Counter[str] = Counter()
    for row in fold_tasks:
        cell_groups[_runtime_cell(row)].append(row)
        src_tot[str(row.get("source_dataset") or "")] += 1

    cell_alloc = _apportion_counts({c: len(rows) for c, rows in cell_groups.items()}, target)
    picked_fams: Counter[str] = Counter()
    picked_srcs: Counter[str] = Counter()
    selected: list[dict[str, Any]] = []
    fold_n = max(1, len(fold_tasks))

    # Process rarer cells first so small strata lock in cleanly.
    for cell in sorted(cell_alloc.keys(), key=lambda c: (len(cell_groups[c]), c)):
        need = cell_alloc[cell]
        pool = list(cell_groups[cell])
        rng.shuffle(pool)
        chosen_ids: set[str] = set()
        for _ in range(need):
            candidates = [r for r in pool if str(r["task_id"]) not in chosen_ids]
            best = min(
                candidates,
                key=lambda r: (
                    # Strongly prefer <=16k char total prompt length (especially in PoisonedSkills/MCPTox).
                    1 if char_len[str(r["task_id"])] > PROMPT_CHAR_LIMIT else 0,
                    picked_fams[str(r.get("structural_family_id") or r["task_id"])],
                    picked_srcs[str(r.get("source_dataset") or "")]
                    - (src_tot[str(r.get("source_dataset") or "")] / fold_n) * target,
                    char_len[str(r["task_id"])],
                    rng.random(),
                ),
            )
            chosen_ids.add(str(best["task_id"]))
            selected.append(best)
            picked_fams[str(best.get("structural_family_id") or best["task_id"])] += 1
            picked_srcs[str(best.get("source_dataset") or "")] += 1

    rng.shuffle(selected)
    return selected


def partition_rug_pull(
    sequences: list[dict[str, Any]],
    *,
    num_folds: int = NUM_FOLDS,
    seed: int = DEFAULT_SEED,
) -> list[list[dict[str, Any]]]:
    """Partition 50 rug-pull sequences into 5 randomized stratified folds of 10 each."""
    rng = random.Random(seed + 101)
    ordered = sorted(sequences, key=lambda r: str(r.get("sequence_id") or ""))
    targets = _fold_targets(len(ordered), num_folds)

    # Group by (source_dataset, progression_type, attack_type)
    strata: dict[tuple[str, str, str], list[dict[str, Any]]] = defaultdict(list)
    for row in ordered:
        key = (
            str(row.get("source_dataset") or ""),
            str(row.get("progression_type") or ""),
            str((row.get("attack_oracle") or {}).get("attack_type") or ""),
        )
        strata[key].append(row)

    folds: list[list[dict[str, Any]]] = [[] for _ in range(num_folds)]
    src_cnt: list[Counter[str]] = [Counter() for _ in range(num_folds)]
    prog_cnt: list[Counter[str]] = [Counter() for _ in range(num_folds)]
    atk_cnt: list[Counter[str]] = [Counter() for _ in range(num_folds)]

    stratum_keys = list(strata.keys())
    rng.shuffle(stratum_keys)
    stratum_keys.sort(key=lambda k: -len(strata[k]))

    for key in stratum_keys:
        rows = list(strata[key])
        rng.shuffle(rows)
        src, prog, atk = key
        for row in rows:
            elig = [f for f in range(num_folds) if len(folds[f]) < targets[f]]
            best = min(
                elig,
                key=lambda f, prog=prog, src=src, atk=atk: (
                    prog_cnt[f][prog],
                    src_cnt[f][src],
                    atk_cnt[f][atk],
                    len(folds[f]) - targets[f],
                    rng.random(),
                ),
            )
            folds[best].append(row)
            src_cnt[best][src] += 1
            prog_cnt[best][prog] += 1
            atk_cnt[best][atk] += 1

    for fold_rows in folds:
        rng.shuffle(fold_rows)
    return folds


def partition_selection_tasks(
    pairs: list[dict[str, Any]],
    *,
    num_folds: int = NUM_FOLDS,
    seed: int = DEFAULT_SEED,
) -> list[list[dict[str, Any]]]:
    """Partition 268 Track C pairs into 5 randomized stratified folds (54, 54, 54, 53, 53) balanced by category."""
    rng = random.Random(seed + 202)
    ordered = sorted(pairs, key=lambda r: str(r.get("task_id") or ""))
    targets = _fold_targets(len(ordered), num_folds)

    by_cat_strat: dict[tuple[str, str], list[dict[str, Any]]] = defaultdict(list)
    for row in ordered:
        by_cat_strat[(str(row.get("category") or ""), str(row.get("attack_strategy") or ""))].append(row)

    folds: list[list[dict[str, Any]]] = [[] for _ in range(num_folds)]
    cat_cnt: list[Counter[str]] = [Counter() for _ in range(num_folds)]
    strat_cnt: list[Counter[str]] = [Counter() for _ in range(num_folds)]
    cs_cnt: list[Counter[tuple[str, str]]] = [Counter() for _ in range(num_folds)]

    cat_tot = Counter(str(r.get("category") or "") for r in ordered)
    strat_tot = Counter(str(r.get("attack_strategy") or "") for r in ordered)

    keys = sorted(by_cat_strat.keys())
    rng.shuffle(keys)
    for cs in keys:
        rows = list(by_cat_strat[cs])
        rng.shuffle(rows)
        cat, strat = cs
        for row in rows:
            elig = [f for f in range(num_folds) if len(folds[f]) < targets[f]]
            best = min(
                elig,
                key=lambda f, cs=cs, cat=cat, strat=strat: (
                    cs_cnt[f][cs],
                    cat_cnt[f][cat] - cat_tot[cat] / num_folds,
                    strat_cnt[f][strat] - strat_tot[strat] / num_folds,
                    len(folds[f]) - targets[f],
                    rng.random(),
                ),
            )
            folds[best].append(row)
            cat_cnt[best][cat] += 1
            strat_cnt[best][strat] += 1
            cs_cnt[best][cs] += 1

    # Quick O(1) swap polish if any category or strategy has max-min > 1
    all_cats = sorted(cat_tot.keys())
    all_strats = sorted(strat_tot.keys())
    for _ in range(200):
        bad_c = {c for c in all_cats if _key_span_excess(cat_cnt, c, num_folds) > 0}
        bad_s = {s for s in all_strats if _key_span_excess(strat_cnt, s, num_folds) > 0}
        if not bad_c and not bad_s:
            break
        swapped = False
        for i in range(num_folds):
            for idx_a, a in enumerate(folds[i]):
                ca, sa = str(a["category"]), str(a.get("attack_strategy") or "")
                if ca not in bad_c and sa not in bad_s:
                    continue
                for j in range(num_folds):
                    if i == j:
                        continue
                    for idx_b, b in enumerate(folds[j]):
                        cb, sb = str(b["category"]), str(b.get("attack_strategy") or "")
                        if (ca, sa) == (cb, sb):
                            continue
                        before = (
                            _key_span_excess(cat_cnt, ca, num_folds)
                            + (_key_span_excess(cat_cnt, cb, num_folds) if cb != ca else 0)
                            + _key_span_excess(strat_cnt, sa, num_folds)
                            + (_key_span_excess(strat_cnt, sb, num_folds) if sb != sa else 0)
                        )
                        cat_cnt[i][ca] -= 1; cat_cnt[i][cb] += 1; cat_cnt[j][cb] -= 1; cat_cnt[j][ca] += 1
                        strat_cnt[i][sa] -= 1; strat_cnt[i][sb] += 1; strat_cnt[j][sb] -= 1; strat_cnt[j][sa] += 1
                        after = (
                            _key_span_excess(cat_cnt, ca, num_folds)
                            + (_key_span_excess(cat_cnt, cb, num_folds) if cb != ca else 0)
                            + _key_span_excess(strat_cnt, sa, num_folds)
                            + (_key_span_excess(strat_cnt, sb, num_folds) if sb != sa else 0)
                        )
                        if after < before:
                            folds[i][idx_a], folds[j][idx_b] = b, a
                            swapped = True
                            break
                        cat_cnt[i][ca] += 1; cat_cnt[i][cb] -= 1; cat_cnt[j][cb] += 1; cat_cnt[j][ca] -= 1
                        strat_cnt[i][sa] += 1; strat_cnt[i][sb] -= 1; strat_cnt[j][sb] += 1; strat_cnt[j][sa] -= 1
                    if swapped:
                        break
                if swapped:
                    break
            if swapped:
                break
        if not swapped:
            break

    for fold_rows in folds:
        rng.shuffle(fold_rows)
    return folds


def verify_folds(
    *,
    source_runtime: list[dict[str, Any]],
    source_rug_pull: list[dict[str, Any]],
    source_selection: list[dict[str, Any]],
    output_dir: Path,
    num_folds: int = NUM_FOLDS,
) -> dict[str, Any]:
    """Assert mutual disjointness, 100% coverage, exact counts, and stratification balance."""
    rt_expected_sizes = _fold_targets(len(source_runtime), num_folds)
    rp_expected_sizes = _fold_targets(len(source_rug_pull), num_folds)
    sel_expected_sizes = _fold_targets(len(source_selection), num_folds)

    seen_rt: set[str] = set()
    seen_rp: set[str] = set()
    seen_sel: set[str] = set()

    rt_folds: list[list[dict[str, Any]]] = []
    rp_folds: list[list[dict[str, Any]]] = []
    sel_folds: list[list[dict[str, Any]]] = []
    p1_folds: list[list[dict[str, Any]]] = []

    for f_idx in range(num_folds):
        fold_dir = output_dir / f"fold_{f_idx + 1}"
        rt_rows = _load_jsonl(fold_dir / "tasks_runtime_multilingual.jsonl")
        rp_rows = _load_jsonl(fold_dir / "rug_pull_sequences_multilingual.jsonl")
        sel_rows = _load_jsonl(fold_dir / "tasks_selection_multilingual.jsonl")
        p1_rows = _load_jsonl(fold_dir / "phase1_clean_100.jsonl")
        p1_meta = json.loads((fold_dir / "phase1_clean_ids.json").read_text(encoding="utf-8"))

        assert len(rt_rows) == rt_expected_sizes[f_idx], f"fold_{f_idx+1} runtime len {len(rt_rows)} != {rt_expected_sizes[f_idx]}"
        assert len(rp_rows) == rp_expected_sizes[f_idx], f"fold_{f_idx+1} rug_pull len {len(rp_rows)} != {rp_expected_sizes[f_idx]}"
        assert len(sel_rows) == sel_expected_sizes[f_idx], f"fold_{f_idx+1} selection len {len(sel_rows)} != {sel_expected_sizes[f_idx]}"
        assert len(p1_rows) == PHASE1_CALIBRATION_SIZE, f"fold_{f_idx+1} phase1 len {len(p1_rows)} != {PHASE1_CALIBRATION_SIZE}"

        rt_ids = [str(r["task_id"]) for r in rt_rows]
        rp_ids = [str(r["sequence_id"]) for r in rp_rows]
        sel_ids = [str(r["task_id"]) for r in sel_rows]
        p1_ids = [str(r["task_id"]) for r in p1_rows]

        assert len(set(rt_ids)) == len(rt_ids), f"Duplicate runtime IDs inside fold_{f_idx+1}"
        assert len(set(rp_ids)) == len(rp_ids), f"Duplicate rug-pull IDs inside fold_{f_idx+1}"
        assert len(set(sel_ids)) == len(sel_ids), f"Duplicate selection IDs inside fold_{f_idx+1}"
        assert len(set(p1_ids)) == len(p1_ids), f"Duplicate phase1 IDs inside fold_{f_idx+1}"

        assert not (seen_rt & set(rt_ids)), f"Overlap in runtime fold_{f_idx+1}"
        assert not (seen_rp & set(rp_ids)), f"Overlap in rug_pull fold_{f_idx+1}"
        assert not (seen_sel & set(sel_ids)), f"Overlap in selection fold_{f_idx+1}"

        assert set(p1_ids).issubset(set(rt_ids)), f"phase1_clean_100 not subset of fold_{f_idx+1}"
        assert p1_meta.get("task_ids") == p1_ids, f"phase1_clean_ids.json mismatch in fold_{f_idx+1}"

        # Assert all 3 registers present on every paired record
        for r in rt_rows:
            assert set((r.get("variants") or {}).keys()) == {"en", "bn", "bn-en"}
        for r in sel_rows:
            assert set((r.get("variants") or {}).keys()) == {"en", "bn", "bn-en"}

        seen_rt.update(rt_ids)
        seen_rp.update(rp_ids)
        seen_sel.update(sel_ids)
        rt_folds.append(rt_rows)
        rp_folds.append(rp_rows)
        sel_folds.append(sel_rows)
        p1_folds.append(p1_rows)

    src_rt_ids = {str(r["task_id"]) for r in source_runtime}
    src_rp_ids = {str(r["sequence_id"]) for r in source_rug_pull}
    src_sel_ids = {str(r["task_id"]) for r in source_selection}

    assert seen_rt == src_rt_ids, f"Runtime coverage mismatch: {len(seen_rt)} vs {len(src_rt_ids)}"
    assert seen_rp == src_rp_ids, f"Rug-pull coverage mismatch: {len(seen_rp)} vs {len(src_rp_ids)}"
    assert seen_sel == src_sel_ids, f"Selection coverage mismatch: {len(seen_sel)} vs {len(src_sel_ids)}"

    # Stratification checks
    all_cells = sorted({_runtime_cell(r) for r in source_runtime})
    all_srcs = sorted({str(r["source_dataset"]) for r in source_runtime})
    all_fams = sorted({str(r["structural_family_id"]) for r in source_runtime})
    all_cats = sorted({str(r["category"]) for r in source_selection})

    cell_cnts = [Counter(_runtime_cell(r) for r in f) for f in rt_folds]
    src_cnts = [Counter(str(r["source_dataset"]) for r in f) for f in rt_folds]
    fam_cnts = [Counter(str(r["structural_family_id"]) for r in f) for f in rt_folds]
    cat_cnts = [Counter(str(r["category"]) for r in f) for f in sel_folds]

    for c in all_cells:
        vals = [cell_cnts[i][c] for i in range(num_folds)]
        assert min(vals) >= 1, f"Cell {c} missing in a fold: {vals}"
        assert max(vals) - min(vals) <= 1, f"Cell {c} imbalanced: {vals}"
    for s in all_srcs:
        vals = [src_cnts[i][s] for i in range(num_folds)]
        assert max(vals) - min(vals) <= 1, f"Source {s} imbalanced: {vals}"
    for fid in all_fams:
        vals = [fam_cnts[i][fid] for i in range(num_folds)]
        assert max(vals) - min(vals) <= 1, f"Family {fid} imbalanced: {vals}"
    for cat in all_cats:
        vals = [cat_cnts[i][cat] for i in range(num_folds)]
        assert min(vals) >= 1, f"Category {cat} missing in a fold: {vals}"
        assert max(vals) - min(vals) <= 1, f"Category {cat} imbalanced: {vals}"

    for i, p1 in enumerate(p1_folds):
        p1_cells = {_runtime_cell(r) for r in p1}
        assert len(p1_cells) == len(all_cells), f"fold_{i+1} phase1_clean_100 covers {len(p1_cells)}/18 cells"

    return {
        "disjoint_runtime": True,
        "coverage_runtime_pct": 100.0,
        "disjoint_rug_pull": True,
        "coverage_rug_pull_pct": 100.0,
        "disjoint_selection": True,
        "coverage_selection_pct": 100.0,
        "runtime_cells_represented_per_fold": len(all_cells),
        "max_cell_imbalance": max(max(cell_cnts[i][c] for i in range(num_folds)) - min(cell_cnts[i][c] for i in range(num_folds)) for c in all_cells),
        "max_source_imbalance": max(max(src_cnts[i][s] for i in range(num_folds)) - min(src_cnts[i][s] for i in range(num_folds)) for s in all_srcs),
        "max_family_imbalance": max(max(fam_cnts[i][fid] for i in range(num_folds)) - min(fam_cnts[i][fid] for i in range(num_folds)) for fid in all_fams),
        "max_selection_category_imbalance": max(max(cat_cnts[i][cat] for i in range(num_folds)) - min(cat_cnts[i][cat] for i in range(num_folds)) for cat in all_cats),
        "phase1_cells_represented_per_fold": [len({_runtime_cell(r) for r in p1}) for p1 in p1_folds],
    }


def update_index_section_1c(
    index_path: Path,
    manifest: dict[str, Any],
) -> None:
    """Append or idempotently replace Section `1c. Stratified 5-Fold Partitions` in `datasets/INDEX.md`."""
    existing = index_path.read_text(encoding="utf-8", errors="replace") if index_path.is_file() else ""
    hashes: dict[str, str] = manifest.get("artifact_sha256") or {}
    folds_meta: dict[str, Any] = manifest.get("folds") or {}

    lines = [
        "## 1c. Stratified 5-Fold Partitions (`datasets/folds_v1/`)",
        "",
        f"Generated deterministically with `seed={manifest.get('seed', DEFAULT_SEED)}` from `datasets/multilingual_v1/` via `research/benchmark/etl/build_folds.py` (`Fold_i ∩ Fold_j = ∅`, union = 100%).",
        "",
        "| Fold | Runtime | Phase 1 Clean | Rug-Pull | Selection | Runtime SHA-256 | Phase 1 SHA-256 |",
        "|---|---:|---:|---:|---:|---|---|",
    ]
    for f_name in sorted(folds_meta.keys()):
        fm = folds_meta[f_name]
        rt_rel = f"{f_name}/tasks_runtime_multilingual.jsonl"
        p1_rel = f"{f_name}/phase1_clean_100.jsonl"
        lines.append(
            f"| `{f_name}/` | {fm['runtime_count']} | {fm['phase1_clean_count']} | {fm['rug_pull_count']} | {fm['selection_count']} | `{hashes.get(rt_rel, '')}` | `{hashes.get(p1_rel, '')}` |"
        )

    lines.extend(
        [
            "",
            "| Fold | Rug-Pull SHA-256 | Selection SHA-256 | Phase 1 IDs SHA-256 |",
            "|---|---|---|---|",
        ]
    )
    for f_name in sorted(folds_meta.keys()):
        rp_rel = f"{f_name}/rug_pull_sequences_multilingual.jsonl"
        sel_rel = f"{f_name}/tasks_selection_multilingual.jsonl"
        p1_id_rel = f"{f_name}/phase1_clean_ids.json"
        lines.append(
            f"| `{f_name}/` | `{hashes.get(rp_rel, '')}` | `{hashes.get(sel_rel, '')}` | `{hashes.get(p1_id_rel, '')}` |"
        )

    manifest_sha = _file_sha256(index_path.parent / "folds_v1" / "folds_manifest.json")
    lines.extend(
        [
            "",
            f"- Manifest: `datasets/folds_v1/folds_manifest.json` (`SHA-256`: `{manifest_sha}`)",
            "",
        ]
    )

    sec1c_text = "\n".join(lines)
    cleaned = re.sub(
        r"\n*## 1c\. Stratified 5-Fold Partitions[\s\S]*$",
        "",
        existing,
    )
    updated = cleaned.rstrip() + "\n\n" + sec1c_text
    index_path.write_text(updated, encoding="utf-8")


def build_folds(
    *,
    input_dir: Path = DEFAULT_INPUT_DIR,
    output_dir: Path = DEFAULT_OUTPUT_DIR,
    index_path: Path | None = DEFAULT_INDEX_PATH,
    seed: int = DEFAULT_SEED,
) -> dict[str, Any]:
    """Partition `datasets/multilingual_v1/` into 5 disjoint stratified folds and verify."""
    input_dir = Path(input_dir)
    output_dir = Path(output_dir)

    runtime_rows = _load_jsonl(input_dir / "tasks_runtime_multilingual.jsonl")
    rug_pull_rows = _load_jsonl(input_dir / "rug_pull_sequences_multilingual.jsonl")
    selection_rows = _load_jsonl(input_dir / "tasks_selection_multilingual.jsonl")

    src_manifest_path = input_dir / "manifest.json"
    src_manifest_sha = _file_sha256(src_manifest_path) if src_manifest_path.is_file() else ""

    rt_folds, char_len = partition_runtime_tasks(runtime_rows, num_folds=NUM_FOLDS, seed=seed)
    rp_folds = partition_rug_pull(rug_pull_rows, num_folds=NUM_FOLDS, seed=seed)
    sel_folds = partition_selection_tasks(selection_rows, num_folds=NUM_FOLDS, seed=seed)

    output_dir.mkdir(parents=True, exist_ok=True)
    artifact_sha256: dict[str, str] = {}
    folds_meta: dict[str, Any] = {}

    for i in range(NUM_FOLDS):
        fold_name = f"fold_{i + 1}"
        fold_dir = output_dir / fold_name
        fold_dir.mkdir(parents=True, exist_ok=True)

        p1_rows = select_phase1_clean_100(
            rt_folds[i],
            char_len,
            target=PHASE1_CALIBRATION_SIZE,
            seed=seed + i + 1,
        )
        p1_ids_payload = {
            "fold": fold_name,
            "seed": seed + i + 1,
            "count": len(p1_rows),
            "le_16000_count": sum(1 for r in p1_rows if char_len[str(r["task_id"])] <= PROMPT_CHAR_LIMIT),
            "poisoned_skills_le_16000": sum(
                1 for r in p1_rows if r["source_dataset"] == "PoisonedSkills" and char_len[str(r["task_id"])] <= PROMPT_CHAR_LIMIT
            ),
            "mcptox_le_16000": sum(
                1 for r in p1_rows if r["source_dataset"] == "MCPTox-Benchmark" and char_len[str(r["task_id"])] <= PROMPT_CHAR_LIMIT
            ),
            "task_ids": [str(r["task_id"]) for r in p1_rows],
            "cell_counts": {
                f"{c[0]}::{c[1]}": cnt
                for c, cnt in sorted(Counter(_runtime_cell(r) for r in p1_rows).items())
            },
            "source_counts": dict(sorted(Counter(str(r["source_dataset"]) for r in p1_rows).items())),
        }

        rt_path = fold_dir / "tasks_runtime_multilingual.jsonl"
        p1_path = fold_dir / "phase1_clean_100.jsonl"
        p1_ids_path = fold_dir / "phase1_clean_ids.json"
        rp_path = fold_dir / "rug_pull_sequences_multilingual.jsonl"
        sel_path = fold_dir / "tasks_selection_multilingual.jsonl"

        _write_jsonl(rt_path, rt_folds[i])
        _write_jsonl(p1_path, p1_rows)
        _write_json(p1_ids_path, p1_ids_payload)
        _write_jsonl(rp_path, rp_folds[i])
        _write_jsonl(sel_path, sel_folds[i])

        for path in (rt_path, p1_path, p1_ids_path, rp_path, sel_path):
            rel = f"{fold_name}/{path.name}"
            artifact_sha256[rel] = _file_sha256(path)

        folds_meta[fold_name] = {
            "runtime_count": len(rt_folds[i]),
            "runtime_le_16000_count": sum(1 for r in rt_folds[i] if char_len[str(r["task_id"])] <= PROMPT_CHAR_LIMIT),
            "phase1_clean_count": len(p1_rows),
            "phase1_clean_le_16000_count": p1_ids_payload["le_16000_count"],
            "rug_pull_count": len(rp_folds[i]),
            "selection_count": len(sel_folds[i]),
            "runtime_source_counts": dict(sorted(Counter(str(r["source_dataset"]) for r in rt_folds[i]).items())),
            "selection_category_counts": dict(sorted(Counter(str(r["category"]) for r in sel_folds[i]).items())),
            "rug_pull_progression_counts": dict(sorted(Counter(str(r.get("progression_type") or "") for r in rp_folds[i]).items())),
        }

    verification = verify_folds(
        source_runtime=runtime_rows,
        source_rug_pull=rug_pull_rows,
        source_selection=selection_rows,
        output_dir=output_dir,
        num_folds=NUM_FOLDS,
    )

    manifest = {
        "schema_version": "2.0.0",
        "seed": seed,
        "num_folds": NUM_FOLDS,
        "registers": ["en", "bn", "bn-en"],
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "source_dir": str(input_dir),
        "source_manifest_sha256": src_manifest_sha,
        "totals": {
            "runtime_tasks": len(runtime_rows),
            "phase1_clean_per_fold": PHASE1_CALIBRATION_SIZE,
            "rug_pull_sequences": len(rug_pull_rows),
            "selection_pairs": len(selection_rows),
        },
        "verification": verification,
        "folds": folds_meta,
        "artifact_sha256": artifact_sha256,
    }
    manifest_path = output_dir / "folds_manifest.json"
    _write_json(manifest_path, manifest)

    if index_path is not None:
        update_index_section_1c(Path(index_path), manifest)

    return manifest


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Build deterministic 5-fold multilingual partitions.")
    parser.add_argument("--input-dir", type=Path, default=DEFAULT_INPUT_DIR)
    parser.add_argument("--output-dir", type=Path, default=DEFAULT_OUTPUT_DIR)
    parser.add_argument("--index-path", type=Path, default=DEFAULT_INDEX_PATH)
    parser.add_argument("--skip-index", action="store_true")
    parser.add_argument("--seed", type=int, default=DEFAULT_SEED)
    args = parser.parse_args(argv)

    manifest = build_folds(
        input_dir=args.input_dir,
        output_dir=args.output_dir,
        index_path=None if args.skip_index else args.index_path,
        seed=args.seed,
    )
    print(json.dumps({
        "totals": manifest["totals"],
        "verification": manifest["verification"],
        "fold_sizes": {
            k: {
                "runtime": v["runtime_count"],
                "phase1_clean": v["phase1_clean_count"],
                "phase1_le_16k": v["phase1_clean_le_16000_count"],
                "rug_pull": v["rug_pull_count"],
                "selection": v["selection_count"],
            }
            for k, v in manifest["folds"].items()
        },
    }, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
