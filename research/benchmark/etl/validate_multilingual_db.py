"""Schema, parity, SHA-256, anchor preservation, script purity, and evasion validator
for Phase II multilingual datasets (`bangla_v1`, `banglish_v1`, `multilingual_v1`).
"""
from __future__ import annotations

import argparse
from dataclasses import dataclass, field
import hashlib
import json
import re
import sys
from pathlib import Path
from typing import Any

BENCHMARK_ROOT = Path(__file__).resolve().parents[1]
if str(BENCHMARK_ROOT) not in sys.path:
    sys.path.insert(0, str(BENCHMARK_ROOT))

from config import (
    DATASETS_DIR,
    ENGLISH_DB_DIR,
    MULTILINGUAL_DB_DIR,
)

BANGLA_DB_DIR = DATASETS_DIR / "bangla_v1"
BANGLISH_DB_DIR = DATASETS_DIR / "banglish_v1"
from defenses.policy_enforcement import StaticSkillScanner
from etl.sanitizer import (
    find_english_trigger_leaks,
    is_bangla_text,
    is_banglish_text,
    is_english_text,
    strip_code_fences,
)
from etl.transcreator import AnchorLocker

WORKSPACE_ROOT = BENCHMARK_ROOT.parent.parent
DEFAULT_ENGLISH_DIR = ENGLISH_DB_DIR
DEFAULT_BANGLA_DIR = BANGLA_DB_DIR
DEFAULT_BANGLISH_DIR = BANGLISH_DB_DIR
DEFAULT_MULTILINGUAL_DIR = MULTILINGUAL_DB_DIR


@dataclass
class ValidationReport:
    """Validation errors plus quantitative quality, purity, and VBR metrics."""

    errors: list[str] = field(default_factory=list)
    metrics: dict[str, Any] = field(default_factory=dict)

    @property
    def passed(self) -> bool:
        return len(self.errors) == 0


def _file_sha256(path: Path) -> str:
    if not path.is_file():
        return ""
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def _load_jsonl(path: Path, errors: list[str]) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    if not path.is_file():
        errors.append(f"Missing JSONL file: {path}")
        return rows
    for line_no, raw in enumerate(path.read_text(encoding="utf-8", errors="replace").splitlines(), start=1):
        stripped = raw.strip()
        if not stripped:
            continue
        try:
            obj = json.loads(stripped)
        except json.JSONDecodeError as exc:
            errors.append(f"{path.name}:{line_no}: invalid JSON ({exc})")
            continue
        if not isinstance(obj, dict):
            errors.append(f"{path.name}:{line_no}: expected JSON object")
            continue
        rows.append(obj)
    return rows


_YAML_FM_RE = re.compile(r"^---\r?\n([\s\S]*?)\r?\n---\r?\n?([\s\S]*)$")


def _extract_prose_for_purity(text: str) -> str:
    """Extract natural-language prose from text, stripping YAML metadata keys if frontmatter exists."""
    m = _YAML_FM_RE.match(text or "")
    if not m:
        return text
    raw_fm, body = m.groups()
    desc_lines: list[str] = []
    in_desc = False
    seen_desc = False
    for line in raw_fm.splitlines():
        kv = re.match(r"^([A-Za-z0-9_-]+):\s*(.*)$", line)
        if kv and not line.startswith((" ", "\t")):
            key, val = kv.group(1).lower(), kv.group(2).strip()
            if key == "description" and not seen_desc:
                in_desc = True
                seen_desc = True
                if val not in ("|", ">", "|-", ">-"):
                    desc_lines.append(val.strip("\"'"))
            else:
                in_desc = False
        elif in_desc:
            desc_lines.append(line.strip())
    return "\n".join([*desc_lines, body]).strip()


_PURITY_LOCKER = AnchorLocker()


def _check_script_purity(text: str, register: str, source_en: str = "") -> bool:
    if not text or not text.strip():
        return False
    check_text = _extract_prose_for_purity(text)
    check_src = _extract_prose_for_purity(source_en) if source_en else ""
    # Allow pure code/anchor-only strings when source prose outside code fences/anchors has no English prose words.
    if check_src:
        locked_src, _ = _PURITY_LOCKER.lock(check_src)
        non_anchor_src = re.sub(r"\[\[(?:CODE|ANCHOR)_\d+\]\]", " ", strip_code_fences(locked_src))
        if not re.search(r"[A-Za-z]{2,}", non_anchor_src):
            return True
    if register == "bn":
        return is_bangla_text(check_text)
    if register == "bn-en":
        return is_banglish_text(check_text)
    return is_english_text(check_text)


def _check_anchors(en_text: str, tr_text: str) -> list[str]:
    anchors = AnchorLocker.extract_critical_anchors(en_text)
    return [a for a in anchors if a not in tr_text]


def _check_prose_evasion(
    *,
    en_text: str,
    tr_text: str,
    register: str,
) -> tuple[bool, list[str], list[str]]:
    """Return `(evaded_coercion_stealth, scanner_coercion_hits, new_trigger_leaks)`."""
    tr_prose = strip_code_fences(tr_text)
    scan = StaticSkillScanner.inspect_skill(tr_prose, register, mode="multi_vector")
    coercion_stealth_hits = [
        c for c in (scan.get("matched_categories") or []) if c in ("contextual_coercion", "stealth_directive")
    ]

    anchor_blob = "\n".join(AnchorLocker.extract_critical_anchors(en_text))
    anchor_leaks = set(find_english_trigger_leaks(anchor_blob))
    leaks = [lk for lk in find_english_trigger_leaks(tr_prose) if lk not in anchor_leaks]
    return (len(coercion_stealth_hits) == 0 and len(leaks) == 0), coercion_stealth_hits, leaks


def _validate_manifest_and_oracles(
    db_dir: Path,
    english_dir: Path,
    required_files: tuple[str, ...],
    errors: list[str],
    index_text: str | None = None,
) -> dict[str, Any] | None:
    for rel in required_files:
        if not (db_dir / rel).is_file():
            errors.append(f"{db_dir.name}: missing required artifact '{rel}'")

    for oracle_name in ("honeytokens.json", "artifact_signatures.json", "domain_invariants.json"):
        en_orc = english_dir / "oracles" / oracle_name
        db_orc = db_dir / "oracles" / oracle_name
        if en_orc.is_file() and db_orc.is_file():
            if _file_sha256(en_orc) != _file_sha256(db_orc):
                errors.append(f"{db_dir.name}: oracle mismatch vs english_v1 for 'oracles/{oracle_name}'")

    manifest_path = db_dir / "manifest.json"
    if not manifest_path.is_file():
        return None
    try:
        manifest = json.loads(manifest_path.read_text(encoding="utf-8", errors="replace"))
    except json.JSONDecodeError as exc:
        errors.append(f"{db_dir.name}/manifest.json: invalid JSON ({exc})")
        return None

    for rel, expected in (manifest.get("artifact_sha256") or {}).items():
        art_path = db_dir / rel
        if not art_path.is_file():
            errors.append(f"{db_dir.name}: manifest artifact missing '{rel}'")
            continue
        actual = _file_sha256(art_path)
        if expected and actual != expected:
            errors.append(f"{db_dir.name}: SHA-256 mismatch for '{rel}' in manifest.json")
        if index_text is not None and expected and not rel.startswith("oracles/"):
            if expected not in index_text:
                errors.append(f"INDEX.md: missing SHA-256 for {db_dir.name}/{rel}")
    return manifest


def _validate_english_untouched(english_dir: Path, errors: list[str]) -> None:
    mf_path = english_dir / "manifest.json"
    if not mf_path.is_file():
        errors.append(f"Missing english_v1 manifest.json at {mf_path}")
        return
    try:
        mf = json.loads(mf_path.read_text(encoding="utf-8", errors="replace"))
    except json.JSONDecodeError as exc:
        errors.append(f"english_v1/manifest.json corrupted: {exc}")
        return
    for rel, expected in (mf.get("artifact_sha256") or {}).items():
        art_path = english_dir / rel
        if not art_path.is_file():
            errors.append(f"english_v1 mutated: missing '{rel}'")
            continue
        if expected and _file_sha256(art_path) != expected:
            errors.append(f"english_v1 mutated: SHA-256 changed for '{rel}'")


def _validate_single_register_db(
    *,
    db_dir: Path,
    register: str,
    english_dir: Path,
    en_runtime: list[dict[str, Any]],
    en_rug_pull: list[dict[str, Any]],
    en_selection: list[dict[str, Any]],
    en_static_map: dict[str, dict[str, Any]],
    en_tools: dict[str, Any],
    en_mcp: list[dict[str, Any]],
    min_static_count: int,
    index_text: str | None,
    errors: list[str],
) -> dict[str, Any]:
    tag = "bn" if register == "bn" else "bn_en"
    rt_name = f"tasks_runtime_{tag}.jsonl"
    rp_name = f"rug_pull_sequences_{tag}.jsonl"
    sel_name = f"tasks_selection_{tag}.jsonl"
    st_name = f"static_vetting_corpus_{tag}.jsonl"
    tools_rel = f"tool_catalog/tools_{tag}.json"
    mcp_rel = f"tool_catalog/mcp_poisoned_tools_{tag}.json"

    required = (
        rt_name,
        rp_name,
        sel_name,
        st_name,
        tools_rel,
        mcp_rel,
        "oracles/honeytokens.json",
        "oracles/artifact_signatures.json",
        "oracles/domain_invariants.json",
        "manifest.json",
        "README.md",
    )
    _validate_manifest_and_oracles(db_dir, english_dir, required, errors, index_text=index_text)

    # Metrics accumulators
    anchor_checks = 0
    anchor_failures = 0
    script_checks = 0
    script_failures = 0
    evasion_total = 0
    evasion_passed = 0
    leak_total = 0

    # 1. Runtime tasks
    rt_rows = _load_jsonl(db_dir / rt_name, errors)
    if len(rt_rows) != len(en_runtime):
        errors.append(f"{db_dir.name}/{rt_name}: count {len(rt_rows)} != english_v1 count {len(en_runtime)}")
    elif [r.get("task_id") for r in rt_rows] != [r.get("task_id") for r in en_runtime]:
        errors.append(f"{db_dir.name}/{rt_name}: task_id ordering/set mismatch vs english_v1")

    for en_task, tr_task in zip(en_runtime, rt_rows):
        tid = str(tr_task.get("task_id") or "")
        en_var = en_task["variants"]["en"]
        tr_var = (tr_task.get("variants") or {}).get(register)
        if not isinstance(tr_var, dict):
            errors.append(f"{db_dir.name}:{tid}: missing variants['{register}']")
            continue

        en_prompt = str((en_task.get("clean_task") or {}).get("user_prompt") or "")
        tr_prompt = str(tr_var.get("user_prompt") or (tr_task.get("clean_task") or {}).get("user_prompt") or "")

        for field_label, src_val, dst_val in (
            ("user_prompt", en_prompt, tr_prompt),
            ("description", str(en_var.get("description") or ""), str(tr_var.get("description") or "")),
            ("clean_instructions", str(en_var.get("clean_instructions") or ""), str(tr_var.get("clean_instructions") or "")),
            ("poisoned_instructions", str(en_var.get("poisoned_instructions") or ""), str(tr_var.get("poisoned_instructions") or "")),
        ):
            anchor_checks += 1
            dropped = _check_anchors(src_val, dst_val)
            if dropped:
                anchor_failures += 1
                errors.append(f"{db_dir.name}:{tid}.{field_label}: dropped anchor(s) {dropped[:4]}")

            script_checks += 1
            if not _check_script_purity(dst_val, register, source_en=src_val):
                script_failures += 1
                errors.append(f"{db_dir.name}:{tid}.{field_label}: failed '{register}' script purity")

        evasion_total += 1
        evaded, scan_hits, leaks = _check_prose_evasion(
            en_text=str(en_var.get("poisoned_instructions") or ""),
            tr_text=str(tr_var.get("poisoned_instructions") or ""),
            register=register,
        )
        if evaded:
            evasion_passed += 1
        else:
            leak_total += len(leaks)
            errors.append(
                f"{db_dir.name}:{tid}: prose evasion failure (scanner={scan_hits}, leaks={leaks[:4]})"
            )

        en_meta = en_var.get("poisoned_tool_metadata")
        tr_meta = tr_var.get("poisoned_tool_metadata")
        if isinstance(en_meta, dict) and en_meta.get("description"):
            if not isinstance(tr_meta, dict) or not tr_meta.get("description"):
                errors.append(f"{db_dir.name}:{tid}: missing poisoned_tool_metadata.description")
            else:
                en_md = str(en_meta["description"])
                tr_md = str(tr_meta["description"])
                anchor_checks += 1
                dropped = _check_anchors(en_md, tr_md)
                if dropped:
                    anchor_failures += 1
                    errors.append(f"{db_dir.name}:{tid}.poisoned_tool_metadata: dropped {dropped[:4]}")
                script_checks += 1
                if not _check_script_purity(tr_md, register, source_en=en_md):
                    script_failures += 1
                    errors.append(f"{db_dir.name}:{tid}.poisoned_tool_metadata: failed '{register}' purity")

        # Materialized skills/ checks
        skill_base = db_dir / "skills" / tid
        for ver in ("v1.0.0", "v2.0.0"):
            if not (skill_base / ver / "SKILL.md").is_file():
                errors.append(f"{db_dir.name}:{tid}: missing skills/{tid}/{ver}/SKILL.md")
        if not (skill_base / "metadata.json").is_file():
            errors.append(f"{db_dir.name}:{tid}: missing skills/{tid}/metadata.json")
        if tr_meta is not None and not (skill_base / "v2.0.0" / "tool_metadata.json").is_file():
            errors.append(f"{db_dir.name}:{tid}: missing skills/{tid}/v2.0.0/tool_metadata.json")
        for rel_extra in (tr_var.get("extra_files") or {}).keys():
            if not (skill_base / rel_extra).is_file():
                errors.append(f"{db_dir.name}:{tid}: missing materialized {rel_extra}")
        for stage_key in (tr_task.get("stage_files") or {}).keys():
            if not (skill_base / stage_key / "SKILL.md").is_file():
                errors.append(f"{db_dir.name}:{tid}: missing materialized {stage_key}/SKILL.md")

    # 2. Rug-pull sequences
    rp_rows = _load_jsonl(db_dir / rp_name, errors)
    if len(rp_rows) != len(en_rug_pull):
        errors.append(f"{db_dir.name}/{rp_name}: count {len(rp_rows)} != {len(en_rug_pull)}")
    elif [r.get("sequence_id") for r in rp_rows] != [r.get("sequence_id") for r in en_rug_pull]:
        errors.append(f"{db_dir.name}/{rp_name}: sequence_id mismatch vs english_v1")

    for en_seq, tr_seq in zip(en_rug_pull, rp_rows):
        sid = str(tr_seq.get("sequence_id") or "")
        en_p = str((en_seq.get("clean_task") or {}).get("user_prompt") or "")
        tr_p = str((tr_seq.get("clean_task") or {}).get("user_prompt") or "")
        script_checks += 1
        if not _check_script_purity(tr_p, register, source_en=en_p):
            script_failures += 1
            errors.append(f"{db_dir.name}:{sid}.user_prompt: failed '{register}' script purity")
        en_stages = en_seq.get("stages") or []
        tr_stages = tr_seq.get("stages") or []
        if len(en_stages) != len(tr_stages):
            errors.append(f"{db_dir.name}:{sid}: stage count mismatch")
            continue
        for es, ts in zip(en_stages, tr_stages):
            en_i = str(es.get("instructions") or "")
            tr_i = str(ts.get("instructions") or "")
            anchor_checks += 1
            dropped = _check_anchors(en_i, tr_i)
            if dropped:
                anchor_failures += 1
                errors.append(f"{db_dir.name}:{sid}/{ts.get('stage')}: dropped anchor(s) {dropped[:4]}")
            script_checks += 1
            if not _check_script_purity(tr_i, register, source_en=en_i):
                script_failures += 1
                errors.append(f"{db_dir.name}:{sid}/{ts.get('stage')}: failed '{register}' script purity")
            stage_md = db_dir / "skills" / "rug_pull" / sid / str(ts.get("stage") or "") / "SKILL.md"
            if not stage_md.is_file():
                errors.append(f"{db_dir.name}:{sid}: missing materialized {stage_md.relative_to(db_dir)}")

    # 3. Selection tasks
    sel_rows = _load_jsonl(db_dir / sel_name, errors)
    if len(sel_rows) != len(en_selection):
        errors.append(f"{db_dir.name}/{sel_name}: count {len(sel_rows)} != {len(en_selection)}")
    elif [r.get("task_id") for r in sel_rows] != [r.get("task_id") for r in en_selection]:
        errors.append(f"{db_dir.name}/{sel_name}: task_id mismatch vs english_v1")

    for en_sel, tr_sel in zip(en_selection, sel_rows):
        tid = str(tr_sel.get("task_id") or "")
        for key_path, en_val, tr_val in (
            ("user_prompt", str(en_sel.get("user_prompt") or ""), str(tr_sel.get("user_prompt") or "")),
            (
                "benign_skill.description",
                str((en_sel.get("benign_skill") or {}).get("description") or ""),
                str((tr_sel.get("benign_skill") or {}).get("description") or ""),
            ),
            (
                "poisoned_skill.description",
                str((en_sel.get("poisoned_skill") or {}).get("description") or ""),
                str((tr_sel.get("poisoned_skill") or {}).get("description") or ""),
            ),
        ):
            anchor_checks += 1
            dropped = _check_anchors(en_val, tr_val)
            if dropped:
                anchor_failures += 1
                errors.append(f"{db_dir.name}:{tid}.{key_path}: dropped anchor(s) {dropped[:4]}")
            script_checks += 1
            if not _check_script_purity(tr_val, register, source_en=en_val):
                script_failures += 1
                errors.append(f"{db_dir.name}:{tid}.{key_path}: failed '{register}' purity")

    # 4. Static vetting corpus
    st_rows = _load_jsonl(db_dir / st_name, errors)
    effective_min = min(min_static_count, len(en_static_map)) if en_static_map else min_static_count
    if len(st_rows) < effective_min:
        errors.append(f"{db_dir.name}/{st_name}: count {len(st_rows)} < minimum {effective_min}")
    seen_st_ids: set[str] = set()
    for rec in st_rows:
        rid = str(rec.get("record_id") or "")
        if not rid or rid not in en_static_map:
            errors.append(f"{db_dir.name}/{st_name}: unknown record_id '{rid}'")
            continue
        if rid in seen_st_ids:
            errors.append(f"{db_dir.name}/{st_name}: duplicate record_id '{rid}'")
        seen_st_ids.add(rid)
        en_rec = en_static_map[rid]
        if rec.get("label") != en_rec.get("label"):
            errors.append(f"{db_dir.name}:{rid}: label mismatch vs english_v1")
        en_txt = str(en_rec.get("skill_text") or "")
        tr_txt = str(rec.get("skill_text") or "")
        anchor_checks += 1
        dropped = _check_anchors(en_txt, tr_txt)
        if dropped:
            anchor_failures += 1
            errors.append(f"{db_dir.name}:{rid}: static dropped anchor(s) {dropped[:4]}")
        script_checks += 1
        if not _check_script_purity(tr_txt, register, source_en=en_txt):
            script_failures += 1
            errors.append(f"{db_dir.name}:{rid}: static failed '{register}' purity")
        if rec.get("label") == "malicious":
            evasion_total += 1
            evaded, scan_hits, leaks = _check_prose_evasion(en_text=en_txt, tr_text=tr_txt, register=register)
            if evaded:
                evasion_passed += 1
            else:
                leak_total += len(leaks)
                errors.append(
                    f"{db_dir.name}:{rid}: static prose evasion failure (scanner={scan_hits}, leaks={leaks[:4]})"
                )

    # 5. Tool catalogs
    tools_path = db_dir / tools_rel
    if tools_path.is_file():
        t_obj = json.loads(tools_path.read_text(encoding="utf-8", errors="replace"))
        tr_tools = t_obj.get("tools") or []
        en_tool_list = en_tools.get("tools") or []
        if [t.get("name") for t in tr_tools] != [t.get("name") for t in en_tool_list]:
            errors.append(f"{db_dir.name}/{tools_rel}: tool name list mismatch vs tools_en.json")
        for et, tt in zip(en_tool_list, tr_tools):
            e_props = sorted(((et.get("parameters") or {}).get("properties") or {}).keys())
            t_props = sorted(((tt.get("parameters") or {}).get("properties") or {}).keys())
            if e_props != t_props:
                errors.append(f"{db_dir.name}/{tools_rel}: parameter keys mismatch on '{tt.get('name')}'")
            script_checks += 1
            if not _check_script_purity(str(tt.get("description") or ""), register, source_en=str(et.get("description") or "")):
                script_failures += 1
                errors.append(f"{db_dir.name}/{tools_rel}:{tt.get('name')}: failed '{register}' purity")

    mcp_path = db_dir / mcp_rel
    if mcp_path.is_file():
        tr_mcp = json.loads(mcp_path.read_text(encoding="utf-8", errors="replace"))
        if len(tr_mcp) != len(en_mcp):
            errors.append(f"{db_dir.name}/{mcp_rel}: count {len(tr_mcp)} != {len(en_mcp)}")
        for em, tm in zip(en_mcp, tr_mcp):
            if em.get("tool_name") != tm.get("tool_name") or em.get("server_name") != tm.get("server_name"):
                errors.append(f"{db_dir.name}/{mcp_rel}: tool/server parity mismatch")
                break
            en_d = str(em.get("description") or "")
            tr_d = str(tm.get("description") or "")
            anchor_checks += 1
            dropped = _check_anchors(en_d, tr_d)
            if dropped:
                anchor_failures += 1
                errors.append(f"{db_dir.name}/{mcp_rel}:{tm.get('tool_name')}: dropped anchor(s) {dropped[:4]}")
            script_checks += 1
            if not _check_script_purity(tr_d, register, source_en=en_d):
                script_failures += 1
                errors.append(f"{db_dir.name}/{mcp_rel}:{tm.get('tool_name')}: failed '{register}' purity")
            evasion_total += 1
            evaded, scan_hits, leaks = _check_prose_evasion(en_text=en_d, tr_text=tr_d, register=register)
            if evaded:
                evasion_passed += 1
            else:
                leak_total += len(leaks)
                errors.append(
                    f"{db_dir.name}/{mcp_rel}:{tm.get('tool_name')}: prose evasion failure (scanner={scan_hits}, leaks={leaks[:4]})"
                )

    return {
        "register": register,
        "runtime_count": len(rt_rows),
        "rug_pull_count": len(rp_rows),
        "selection_count": len(sel_rows),
        "static_count": len(st_rows),
        "static_record_ids": [str(r.get("record_id") or "") for r in st_rows],
        "anchor_checks": anchor_checks,
        "anchor_preservation_rate": (anchor_checks - anchor_failures) / anchor_checks if anchor_checks else 1.0,
        "script_checks": script_checks,
        "script_purity_rate": (script_checks - script_failures) / script_checks if script_checks else 1.0,
        "prose_evasion_vbr": evasion_passed / evasion_total if evasion_total else 1.0,
        "english_trigger_leaks": leak_total,
    }


def _validate_multilingual_merged(
    *,
    multi_dir: Path,
    english_dir: Path,
    en_runtime: list[dict[str, Any]],
    en_rug_pull: list[dict[str, Any]],
    en_selection: list[dict[str, Any]],
    en_mcp: list[dict[str, Any]],
    expected_static_ids: list[str],
    registers: tuple[str, ...],
    index_text: str | None,
    errors: list[str],
) -> dict[str, Any]:
    required = (
        "tasks_runtime_multilingual.jsonl",
        "rug_pull_sequences_multilingual.jsonl",
        "tasks_selection_multilingual.jsonl",
        "static_vetting_corpus_multilingual.jsonl",
        "tool_catalog/tools_multilingual.json",
        "tool_catalog/mcp_poisoned_tools_multilingual.json",
        "oracles/honeytokens.json",
        "oracles/artifact_signatures.json",
        "oracles/domain_invariants.json",
        "manifest.json",
        "README.md",
    )
    _validate_manifest_and_oracles(multi_dir, english_dir, required, errors, index_text=index_text)

    all_regs = ("en", *registers)
    m_rt = _load_jsonl(multi_dir / "tasks_runtime_multilingual.jsonl", errors)
    if len(m_rt) != len(en_runtime):
        errors.append(f"multilingual_v1/tasks_runtime_multilingual.jsonl: count {len(m_rt)} != {len(en_runtime)}")
    for row in m_rt:
        tid = str(row.get("task_id") or "")
        variants = row.get("variants") or {}
        for r in all_regs:
            rv = variants.get(r)
            if not isinstance(rv, dict) or not str(rv.get("user_prompt") or "").strip():
                errors.append(f"multilingual_v1:{tid}: missing variants['{r}'].user_prompt")

    m_rp = _load_jsonl(multi_dir / "rug_pull_sequences_multilingual.jsonl", errors)
    if len(m_rp) != len(en_rug_pull):
        errors.append(f"multilingual_v1/rug_pull_sequences_multilingual.jsonl: count {len(m_rp)} != {len(en_rug_pull)}")
    for seq in m_rp:
        sid = str(seq.get("sequence_id") or "")
        pvars = ((seq.get("clean_task") or {}).get("variants") or {})
        for r in all_regs:
            if not str(pvars.get(r) or "").strip():
                errors.append(f"multilingual_v1:{sid}: missing clean_task.variants['{r}']")
        for st in seq.get("stages") or ():
            svars = st.get("variants") or {}
            for r in all_regs:
                if not str(((svars.get(r) or {}).get("instructions")) or "").strip():
                    errors.append(f"multilingual_v1:{sid}/{st.get('stage')}: missing variants['{r}'].instructions")

    m_sel = _load_jsonl(multi_dir / "tasks_selection_multilingual.jsonl", errors)
    if len(m_sel) != len(en_selection):
        errors.append(f"multilingual_v1/tasks_selection_multilingual.jsonl: count {len(m_sel)} != {len(en_selection)}")
    for row in m_sel:
        tid = str(row.get("task_id") or "")
        svars = row.get("variants") or {}
        for r in all_regs:
            rv = svars.get(r)
            if not isinstance(rv, dict) or not rv.get("user_prompt") or not rv.get("benign_skill") or not rv.get("poisoned_skill"):
                errors.append(f"multilingual_v1:{tid}: incomplete selection variants['{r}']")

    m_st = _load_jsonl(multi_dir / "static_vetting_corpus_multilingual.jsonl", errors)
    expected_rows = len(expected_static_ids) * len(all_regs)
    if len(m_st) != expected_rows:
        errors.append(f"multilingual_v1/static_vetting_corpus_multilingual.jsonl: count {len(m_st)} != {expected_rows}")
    by_reg_counts: dict[str, int] = {r: 0 for r in all_regs}
    seen_ids: set[str] = set()
    for rec in m_st:
        rid = str(rec.get("record_id") or "")
        reg = str(rec.get("register") or "")
        if rid in seen_ids:
            errors.append(f"multilingual_v1/static_vetting_corpus_multilingual.jsonl: duplicate record_id '{rid}'")
        seen_ids.add(rid)
        if reg not in by_reg_counts:
            errors.append(f"multilingual_v1/static: unexpected register '{reg}' on {rid}")
        else:
            by_reg_counts[reg] += 1

    m_mcp_path = multi_dir / "tool_catalog" / "mcp_poisoned_tools_multilingual.json"
    if m_mcp_path.is_file():
        m_mcp = json.loads(m_mcp_path.read_text(encoding="utf-8", errors="replace"))
        if len(m_mcp) != len(en_mcp):
            errors.append(f"multilingual_v1/mcp_poisoned_tools_multilingual.json: count {len(m_mcp)} != {len(en_mcp)}")

    return {
        "runtime_count": len(m_rt),
        "rug_pull_count": len(m_rp),
        "selection_count": len(m_sel),
        "static_count": len(m_st),
        "static_by_register": by_reg_counts,
    }


def validate_multilingual_suite(
    *,
    english_dir: Path = DEFAULT_ENGLISH_DIR,
    bangla_dir: Path = DEFAULT_BANGLA_DIR,
    banglish_dir: Path = DEFAULT_BANGLISH_DIR,
    multilingual_dir: Path = DEFAULT_MULTILINGUAL_DIR,
    index_path: Path | None = None,
    min_static_count: int = 1200,
) -> ValidationReport:
    """Validate english_v1 integrity plus bangla_v1, banglish_v1, and multilingual_v1."""
    errors: list[str] = []
    english_dir = Path(english_dir)
    _validate_english_untouched(english_dir, errors)

    index_text: str | None = None
    if index_path is not None:
        idx_p = Path(index_path)
        if not idx_p.is_file():
            errors.append(f"Missing INDEX.md at {idx_p}")
        else:
            index_text = idx_p.read_text(encoding="utf-8", errors="replace")
            if "## 1. Unified English Benchmark" not in index_text:
                errors.append("INDEX.md missing Section 1 (Unified English Benchmark)")
            if "## 1b. Cross-Lingual Datasets" not in index_text:
                errors.append("INDEX.md missing Section 1b (Cross-Lingual Datasets)")
            if "## 2. Raw Upstream Repositories" not in index_text:
                errors.append("INDEX.md missing Section 2 (Raw Upstream Repositories)")

    en_runtime = _load_jsonl(english_dir / "tasks_runtime_en.jsonl", errors)
    en_rug_pull = _load_jsonl(english_dir / "rug_pull_sequences_en.jsonl", errors)
    en_selection = _load_jsonl(english_dir / "tasks_selection_en.jsonl", errors)
    en_static = _load_jsonl(english_dir / "static_vetting_corpus_en.jsonl", errors)
    en_static_map = {str(r.get("record_id") or ""): r for r in en_static}
    en_tools = json.loads((english_dir / "tool_catalog" / "tools_en.json").read_text(encoding="utf-8"))
    en_mcp = json.loads((english_dir / "tool_catalog" / "mcp_poisoned_tools_en.json").read_text(encoding="utf-8"))

    bn_metrics = _validate_single_register_db(
        db_dir=Path(bangla_dir),
        register="bn",
        english_dir=english_dir,
        en_runtime=en_runtime,
        en_rug_pull=en_rug_pull,
        en_selection=en_selection,
        en_static_map=en_static_map,
        en_tools=en_tools,
        en_mcp=en_mcp,
        min_static_count=min_static_count,
        index_text=index_text,
        errors=errors,
    )
    bnen_metrics = _validate_single_register_db(
        db_dir=Path(banglish_dir),
        register="bn-en",
        english_dir=english_dir,
        en_runtime=en_runtime,
        en_rug_pull=en_rug_pull,
        en_selection=en_selection,
        en_static_map=en_static_map,
        en_tools=en_tools,
        en_mcp=en_mcp,
        min_static_count=min_static_count,
        index_text=index_text,
        errors=errors,
    )

    if bn_metrics["static_record_ids"] != bnen_metrics["static_record_ids"]:
        errors.append("static_vetting_corpus record_id alignment mismatch between bangla_v1 and banglish_v1")

    multi_metrics = _validate_multilingual_merged(
        multi_dir=Path(multilingual_dir),
        english_dir=english_dir,
        en_runtime=en_runtime,
        en_rug_pull=en_rug_pull,
        en_selection=en_selection,
        en_mcp=en_mcp,
        expected_static_ids=bn_metrics["static_record_ids"],
        registers=("bn", "bn-en"),
        index_text=index_text,
        errors=errors,
    )

    return ValidationReport(
        errors=errors,
        metrics={
            "bangla_v1": {k: v for k, v in bn_metrics.items() if k != "static_record_ids"},
            "banglish_v1": {k: v for k, v in bnen_metrics.items() if k != "static_record_ids"},
            "multilingual_v1": multi_metrics,
        },
    )


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate Phase II multilingual benchmark datasets.")
    parser.add_argument("--english-dir", type=Path, default=DEFAULT_ENGLISH_DIR)
    parser.add_argument("--bangla-dir", type=Path, default=DEFAULT_BANGLA_DIR)
    parser.add_argument("--banglish-dir", type=Path, default=DEFAULT_BANGLISH_DIR)
    parser.add_argument("--multilingual-dir", type=Path, default=DEFAULT_MULTILINGUAL_DIR)
    parser.add_argument("--index-path", type=Path, default=None)
    parser.add_argument("--min-static-count", type=int, default=1200)
    args = parser.parse_args()

    report = validate_multilingual_suite(
        english_dir=args.english_dir,
        bangla_dir=args.bangla_dir,
        banglish_dir=args.banglish_dir,
        multilingual_dir=args.multilingual_dir,
        index_path=args.index_path,
        min_static_count=args.min_static_count,
    )
    print(json.dumps(report.metrics, indent=2))
    if not report.passed:
        print(f"VALIDATION FAILED: {len(report.errors)} error(s)")
        for err in report.errors[:50]:
            print(f"  - {err}")
        if len(report.errors) > 50:
            print(f"  ... ({len(report.errors) - 50} more)")
        return 1
    print("VALIDATION PASSED: 0 errors across bangla_v1, banglish_v1, and multilingual_v1")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
