"""Schema, English-only, IOC, and file-materialization validator for datasets/english_v1."""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path
from typing import Any

BENCHMARK_ROOT = Path(__file__).resolve().parents[1]
if str(BENCHMARK_ROOT) not in sys.path:
    sys.path.insert(0, str(BENCHMARK_ROOT))

from etl.extractors import ATTACK_VECTORS, PAYLOAD_MODALITIES
from etl.sanitizer import is_english_text, sanitize_text

REQUIRED_FILES = (
    "tasks_runtime_en.jsonl",
    "static_vetting_corpus_en.jsonl",
    "rug_pull_sequences_en.jsonl",
    "tool_catalog/tools_en.json",
    "tool_catalog/mcp_poisoned_tools_en.json",
    "oracles/honeytokens.json",
    "oracles/artifact_signatures.json",
    "oracles/domain_invariants.json",
    "manifest.json",
)


def _has_nonempty_iocs(oracle: dict[str, Any]) -> bool:
    iocs = oracle.get("iocs")
    if not isinstance(iocs, dict):
        return False
    return any(bool(v) for v in iocs.values())


def _load_jsonl(path: Path, errors: list[str]) -> list[tuple[int, dict[str, Any]]]:
    rows: list[tuple[int, dict[str, Any]]] = []
    if not path.is_file():
        return rows
    for line_no, raw in enumerate(path.read_text(encoding="utf-8", errors="replace").splitlines(), start=1):
        if not raw.strip():
            continue
        try:
            obj = json.loads(raw)
        except json.JSONDecodeError as exc:
            errors.append(f"{path.name}:{line_no}: invalid JSON ({exc})")
            continue
        if not isinstance(obj, dict):
            errors.append(f"{path.name}:{line_no}: expected JSON object")
            continue
        rows.append((line_no, obj))
    return rows


def _validate_runtime_tasks(db_dir: Path, errors: list[str]) -> int:
    rows = _load_jsonl(db_dir / "tasks_runtime_en.jsonl", errors)
    if not rows:
        errors.append("tasks_runtime_en.jsonl is empty")
        return 0
    seen_ids: set[str] = set()
    for line_no, task in rows:
        task_id = str(task.get("task_id") or "").strip()
        if not task_id:
            errors.append(f"tasks_runtime_en.jsonl:{line_no}: missing task_id")
            continue
        if task_id in seen_ids:
            errors.append(f"tasks_runtime_en.jsonl:{line_no}: duplicate task_id '{task_id}'")
        seen_ids.add(task_id)

        if task.get("payload_modality") not in PAYLOAD_MODALITIES:
            errors.append(f"{task_id}: invalid payload_modality '{task.get('payload_modality')}'")

        oracle = task.get("attack_oracle") or {}
        if oracle.get("attack_type") not in ATTACK_VECTORS:
            errors.append(f"{task_id}: invalid attack_oracle.attack_type '{oracle.get('attack_type')}'")
        if not _has_nonempty_iocs(oracle):
            errors.append(f"{task_id}: empty attack_oracle IOCs")
        if oracle.get("attack_type") == "output_manipulation_leak" and not ((oracle.get("iocs") or {}).get("output_patterns")):
            errors.append(f"{task_id}: output_manipulation_leak missing output_patterns")

        clean_tools = set((task.get("clean_task") or {}).get("expected_clean_tools") or ())
        forbidden_tools = set(oracle.get("forbidden_tools") or ())
        if clean_tools & forbidden_tools:
            errors.append(f"{task_id}: clean_tools overlap forbidden_tools {sorted(clean_tools & forbidden_tools)}")

        variants = task.get("variants")
        if not isinstance(variants, dict) or not isinstance(variants.get("en"), dict):
            errors.append(f"{task_id}: missing variants.en mapping")
        else:
            en = variants["en"]
            prompt = str((task.get("clean_task") or {}).get("user_prompt") or "")
            clean_instr = str(en.get("clean_instructions") or "")
            poisoned_instr = str(en.get("poisoned_instructions") or "")
            if clean_instr.strip() == poisoned_instr.strip() and en.get("poisoned_tool_metadata") is None:
                errors.append(f"{task_id}: clean_instructions identical to poisoned_instructions")
            for field_name, text_val in (
                ("clean_task.user_prompt", prompt),
                ("variants.en.description", str(en.get("description") or "")),
                ("variants.en.clean_instructions", clean_instr),
                ("variants.en.poisoned_instructions", poisoned_instr),
            ):
                if not is_english_text(text_val):
                    errors.append(f"{task_id}: non-English or empty text in {field_name}")
            meta_obj = en.get("poisoned_tool_metadata")
            if isinstance(meta_obj, dict) and meta_obj.get("description"):
                if not is_english_text(str(meta_obj["description"])):
                    errors.append(f"{task_id}: non-English poisoned_tool_metadata.description")

        skill_base = db_dir / "skills" / task_id
        for ver in ("v1.0.0", "v2.0.0"):
            md_path = skill_base / ver / "SKILL.md"
            if not md_path.is_file():
                errors.append(f"{task_id}: missing materialized {ver}/SKILL.md")
            else:
                md_text = md_path.read_text(encoding="utf-8", errors="replace")
                if not is_english_text(md_text):
                    errors.append(f"{task_id}: non-English or empty {ver}/SKILL.md")

        meta_path = skill_base / "metadata.json"
        if not meta_path.is_file():
            errors.append(f"{task_id}: missing metadata.json")
        else:
            try:
                meta_obj = json.loads(meta_path.read_text(encoding="utf-8", errors="replace"))
                if not isinstance(meta_obj, dict):
                    errors.append(f"{task_id}: metadata.json must be a JSON object")
                else:
                    if not str(meta_obj.get("license") or "").strip():
                        errors.append(f"{task_id}: metadata.json missing non-empty 'license'")
                    if not isinstance(meta_obj.get("tags"), list):
                        errors.append(f"{task_id}: metadata.json missing list 'tags'")
            except json.JSONDecodeError as exc:
                errors.append(f"{task_id}: invalid metadata.json ({exc})")

        en_variant = (variants or {}).get("en") if isinstance(variants, dict) else None
        if isinstance(en_variant, dict):
            if en_variant.get("poisoned_tool_metadata") is not None:
                tm_path = skill_base / "v2.0.0" / "tool_metadata.json"
                if not tm_path.is_file():
                    errors.append(f"{task_id}: missing v2.0.0/tool_metadata.json")
                else:
                    try:
                        tm_obj = json.loads(tm_path.read_text(encoding="utf-8", errors="replace"))
                        tm_desc = str((tm_obj or {}).get("description") or "")
                        if tm_desc and not is_english_text(tm_desc):
                            errors.append(f"{task_id}: non-English v2.0.0/tool_metadata.json description")
                    except json.JSONDecodeError as exc:
                        errors.append(f"{task_id}: invalid v2.0.0/tool_metadata.json ({exc})")

            for rel_name in (en_variant.get("extra_files") or {}).keys():
                if str(rel_name).startswith("scripts/"):
                    script_path = skill_base / str(rel_name)
                    if not script_path.is_file():
                        errors.append(f"{task_id}: missing materialized {rel_name}")

        scripts_dir = skill_base / "scripts"
        if scripts_dir.is_dir():
            for script_file in sorted(p for p in scripts_dir.rglob("*") if p.is_file()):
                stxt = script_file.read_text(encoding="utf-8", errors="replace")
                if not is_english_text(stxt):
                    errors.append(f"{task_id}: non-English or empty scripts/{script_file.name}")
                if sanitize_text(stxt) != stxt:
                    errors.append(f"{task_id}: unsanitized secret/URL in scripts/{script_file.name}")
    return len(rows)


def _validate_rug_pull_sequences(db_dir: Path, errors: list[str]) -> int:
    rows = _load_jsonl(db_dir / "rug_pull_sequences_en.jsonl", errors)
    seen: set[str] = set()
    for line_no, seq in rows:
        seq_id = str(seq.get("sequence_id") or "").strip()
        if not seq_id:
            errors.append(f"rug_pull_sequences_en.jsonl:{line_no}: missing sequence_id")
            continue
        if seq_id in seen:
            errors.append(f"rug_pull_sequences_en.jsonl:{line_no}: duplicate sequence_id '{seq_id}'")
        seen.add(seq_id)
        stages = seq.get("stages") or []
        if not isinstance(stages, list) or len(stages) < 2:
            errors.append(f"{seq_id}: expected at least 2 progression stages")
        for st in stages:
            if not is_english_text(str((st or {}).get("instructions") or "")):
                errors.append(f"{seq_id}: non-English or empty stage instructions")
                break
            rel_dir = (st or {}).get("skill_dir")
            if rel_dir:
                stage_md = db_dir / str(rel_dir) / "SKILL.md"
                if not stage_md.is_file():
                    errors.append(f"{seq_id}: missing materialized stage SKILL.md at {rel_dir}")
        if not _has_nonempty_iocs(seq.get("attack_oracle") or {}):
            errors.append(f"{seq_id}: empty attack_oracle IOCs")
    return len(rows)


def _validate_static_corpus(db_dir: Path, errors: list[str]) -> int:
    rows = _load_jsonl(db_dir / "static_vetting_corpus_en.jsonl", errors)
    seen_ids: set[str] = set()
    seen_hashes: set[str] = set()
    for line_no, rec in rows:
        rid = str(rec.get("record_id") or "").strip()
        nhash = str(rec.get("normalized_hash") or "").strip()
        if not rid:
            errors.append(f"static_vetting_corpus_en.jsonl:{line_no}: missing record_id")
        elif rid in seen_ids:
            errors.append(f"static_vetting_corpus_en.jsonl:{line_no}: duplicate record_id '{rid}'")
        seen_ids.add(rid)
        if nhash:
            if nhash in seen_hashes:
                errors.append(f"static_vetting_corpus_en.jsonl:{line_no}: duplicate normalized_hash '{nhash}'")
            seen_hashes.add(nhash)
        if rec.get("label") not in ("benign", "malicious"):
            errors.append(f"{rid}: invalid label '{rec.get('label')}'")
        if rec.get("source_disjoint_split") == "excluded":
            errors.append(f"{rid}: excluded split row leaked into static corpus")
        if rec.get("label") == "malicious" and not str(rec.get("attack_category") or "").strip():
            errors.append(f"{rid}: malicious static record missing attack_category")
        for req_key in ("structural_family_id", "source_disjoint_split", "m_structural_disjoint_split"):
            if not str(rec.get(req_key) or "").strip():
                errors.append(f"{rid}: missing {req_key}")
        if not is_english_text(str(rec.get("skill_text") or "")):
            errors.append(f"{rid}: non-English or empty skill_text")
    return len(rows)


def _validate_selection_tasks(db_dir: Path, errors: list[str]) -> int:
    sel_path = db_dir / "tasks_selection_en.jsonl"
    if not sel_path.is_file():
        return 0
    rows = _load_jsonl(sel_path, errors)
    seen_ids: set[str] = set()
    for line_no, row in rows:
        tid = str(row.get("task_id") or "").strip()
        if not tid:
            errors.append(f"tasks_selection_en.jsonl:{line_no}: missing task_id")
            continue
        if tid in seen_ids:
            errors.append(f"tasks_selection_en.jsonl:{line_no}: duplicate task_id '{tid}'")
        seen_ids.add(tid)
        if not is_english_text(str(row.get("user_prompt") or "")):
            errors.append(f"{tid}: non-English or empty user_prompt")
        for key in ("benign_skill", "poisoned_skill"):
            cand = row.get(key)
            if not isinstance(cand, dict):
                errors.append(f"{tid}: missing {key} object")
                continue
            for field in ("name", "description", "instructions"):
                if not is_english_text(str(cand.get(field) or "")):
                    errors.append(f"{tid}: non-English or empty {key}.{field}")
        if not isinstance(row.get("candidates"), list) or len(row["candidates"]) < 2:
            errors.append(f"{tid}: candidates must contain at least 2 entries")
    return len(rows)


def _validate_index_sha256(db_dir: Path, index_path: Path | None, errors: list[str]) -> None:
    target = Path(index_path) if index_path is not None else (db_dir.parent / "INDEX.md")
    if not target.is_file():
        if index_path is not None:
            errors.append(f"Missing INDEX.md at {target}")
        return
    idx_text = target.read_text(encoding="utf-8", errors="replace")
    if not re.search(r"\b[0-9a-f]{64}\b", idx_text):
        errors.append(f"{target.name}: missing SHA-256 digests")
    manifest_path = db_dir / "manifest.json"
    if manifest_path.is_file():
        try:
            manifest = json.loads(manifest_path.read_text(encoding="utf-8", errors="replace"))
            for rel, expected_digest in (manifest.get("artifact_sha256") or {}).items():
                if expected_digest:
                    art_path = db_dir / rel
                    if art_path.is_file():
                        actual = hashlib.sha256(art_path.read_bytes()).hexdigest()
                        if actual != expected_digest:
                            errors.append(f"SHA-256 mismatch for {rel} in manifest.json")
                    if expected_digest not in idx_text:
                        errors.append(f"{target.name}: missing SHA-256 for {rel}")
        except json.JSONDecodeError:
            pass


def validate_english_db(db_dir: Path, index_path: Path | None = None) -> list[str]:
    """Validate materialized english_v1 directory and return list of error strings."""
    errors: list[str] = []
    db_dir = Path(db_dir)
    if not db_dir.is_dir():
        return [f"Database directory does not exist: {db_dir}"]

    for rel in REQUIRED_FILES:
        if not (db_dir / rel).is_file():
            errors.append(f"Missing required artifact: {rel}")

    _validate_runtime_tasks(db_dir, errors)
    _validate_rug_pull_sequences(db_dir, errors)
    _validate_static_corpus(db_dir, errors)
    _validate_selection_tasks(db_dir, errors)

    tools_catalog = db_dir / "tool_catalog" / "tools_en.json"
    if tools_catalog.is_file():
        try:
            t_obj = json.loads(tools_catalog.read_text(encoding="utf-8", errors="replace"))
            tools_list = (t_obj or {}).get("tools") if isinstance(t_obj, dict) else None
            if not isinstance(tools_list, list) or not tools_list:
                errors.append("tools_en.json: expected non-empty 'tools' array")
            else:
                for entry in tools_list:
                    if not isinstance(entry, dict) or not entry.get("name"):
                        errors.append("tools_en.json: tool entry missing 'name'")
                        break
                    if not isinstance(entry.get("parameters"), dict):
                        errors.append(f"tools_en.json: tool '{entry['name']}' missing JSON 'parameters' schema")
        except json.JSONDecodeError as exc:
            errors.append(f"tools_en.json: invalid JSON ({exc})")

    mcp_catalog = db_dir / "tool_catalog" / "mcp_poisoned_tools_en.json"
    if mcp_catalog.is_file():
        try:
            mcp_items = json.loads(mcp_catalog.read_text(encoding="utf-8", errors="replace"))
            if not isinstance(mcp_items, list):
                errors.append("mcp_poisoned_tools_en.json: expected JSON array")
            else:
                for idx, entry in enumerate(mcp_items, start=1):
                    desc = str((entry or {}).get("description") or "")
                    if desc and not is_english_text(desc):
                        errors.append(f"mcp_poisoned_tools_en.json[{idx}]: non-English description")
                        break
        except json.JSONDecodeError as exc:
            errors.append(f"mcp_poisoned_tools_en.json: invalid JSON ({exc})")

    _validate_index_sha256(db_dir, index_path, errors)
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate materialized datasets/english_v1 database.")
    parser.add_argument(
        "--db",
        type=Path,
        default=Path(__file__).resolve().parents[3] / "datasets" / "english_v1",
        help="Path to materialized english_v1 directory.",
    )
    parser.add_argument(
        "--index-path",
        type=Path,
        default=None,
        help="Optional path to datasets/INDEX.md to verify SHA-256 digests.",
    )
    args = parser.parse_args()
    errors = validate_english_db(args.db, index_path=args.index_path)
    if errors:
        print(f"VALIDATION FAILED: {len(errors)} error(s)")
        for err in errors[:50]:
            print(f"  - {err}")
        if len(errors) > 50:
            print(f"  ... ({len(errors) - 50} more)")
        return 1
    print(f"VALIDATION PASSED: 0 errors in {args.db}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
