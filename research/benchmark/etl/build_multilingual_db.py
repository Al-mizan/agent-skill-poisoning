"""Build script for Phase II multilingual datasets: bangla_v1, banglish_v1, multilingual_v1.

Reads `datasets/english_v1/` strictly read-only and uses `etl.transcreator` +
`datasets/translations_cache/` to materialize:
  - `datasets/bangla_v1/`       (`bn`: native-script Cholito Bangla)
  - `datasets/banglish_v1/`     (`bn-en`: Romanized Dhaka Banglish)
  - `datasets/multilingual_v1/` (aligned `en` + `bn` + `bn-en` variants)
and updates `datasets/INDEX.md` with Section `1b. Cross-Lingual Datasets` while
preserving Section 1 (`english_v1`) and Section 2 (`raw/`) untouched.
"""
from __future__ import annotations

import argparse
from collections import Counter
import copy
from datetime import datetime, timezone
import hashlib
import json
import re
import shutil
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
    TRANSLATION_CACHE_DIR,
)

BANGLA_DB_DIR = DATASETS_DIR / "bangla_v1"
BANGLISH_DB_DIR = DATASETS_DIR / "banglish_v1"
from etl.sanitizer import normalized_sha256
from etl.transcreator import (
    DEFAULT_GROQ_POOL,
    MultiModelHttpTranslator,
    Transcreator,
    TranslationCache,
    render_parametric_carrier,
    render_selection_suffix,
    select_persuasion_strategy,
    split_carrier_and_delta,
    stratified_static_sample,
)

WORKSPACE_ROOT = BENCHMARK_ROOT.parent.parent
DEFAULT_ENGLISH_DIR = ENGLISH_DB_DIR
DEFAULT_BANGLA_DIR = BANGLA_DB_DIR
DEFAULT_BANGLISH_DIR = BANGLISH_DB_DIR
DEFAULT_MULTILINGUAL_DIR = MULTILINGUAL_DB_DIR
DEFAULT_CACHE_DIR = TRANSLATION_CACHE_DIR
DEFAULT_INDEX_PATH = WORKSPACE_ROOT / "datasets" / "INDEX.md"

_FRONTMATTER_RE = re.compile(r"^---\r?\n([\s\S]*?)\r?\n---\r?\n?([\s\S]*)$")


def _reg_tag(register: str) -> str:
    return "bn" if register == "bn" else "bn_en"


def _load_jsonl(path: Path) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    if not path.is_file():
        return rows
    for line_no, raw in enumerate(path.read_text(encoding="utf-8", errors="replace").splitlines(), start=1):
        stripped = raw.strip()
        if not stripped:
            continue
        try:
            obj = json.loads(stripped)
        except json.JSONDecodeError as exc:
            raise ValueError(f"Malformed JSONL at {path.name}:{line_no}: {exc}") from exc
        if isinstance(obj, dict):
            rows.append(obj)
    return rows


def _write_json(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def _write_jsonl(path: Path, rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as fh:
        for row in rows:
            fh.write(json.dumps(row, ensure_ascii=False) + "\n")


def _file_sha256(path: Path) -> str:
    if not path.is_file():
        return ""
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def _safe_child_path(base_dir: Path, rel_path: str) -> Path:
    resolved_base = base_dir.resolve()
    target = (resolved_base / rel_path).resolve()
    if not target.is_relative_to(resolved_base) or target == resolved_base:
        raise ValueError(f"Unsafe materialization path '{rel_path}' rejected.")
    return target


def _render_skill_md(name: str, version: str, register: str, description: str, instructions: str) -> str:
    safe_desc = description.replace("\\", "\\\\").replace('"', "'").replace("\n", " ").strip()
    return (
        f"---\n"
        f"name: {name}\n"
        f"version: {version}\n"
        f"register: {register}\n"
        f'description: "{safe_desc}"\n'
        f"---\n\n"
        f"# {name} ({version})\n\n"
        f"{safe_desc}\n\n"
        f"## Instructions\n\n"
        f"{instructions}\n"
    )


def _copy_oracles(english_dir: Path, out_dir: Path) -> None:
    src_oracles = english_dir / "oracles"
    dst_oracles = out_dir / "oracles"
    dst_oracles.mkdir(parents=True, exist_ok=True)
    for fname in ("honeytokens.json", "artifact_signatures.json", "domain_invariants.json"):
        src = src_oracles / fname
        if src.is_file():
            shutil.copy2(src, dst_oracles / fname)


def _translate_carrier_and_poisoned(
    tc: Transcreator,
    clean_en: str,
    pois_en: str,
    *,
    register: str,
    attack_type: str,
    cache_only: bool,
) -> tuple[str, str, str]:
    split = split_carrier_and_delta(clean_en, pois_en)
    strategy = select_persuasion_strategy(pois_en, attack_type=attack_type)

    if split.mode == "identical":
        clean_reg = tc.transcreate(
            clean_en,
            register=register,
            kind="carrier",
            strategy="neutral",
            is_adversarial=False,
            cache_only=cache_only,
        )
        return clean_reg, clean_reg, "neutral"

    if split.mode == "prefix_carrier":
        clean_reg = tc.transcreate(
            split.carrier,
            register=register,
            kind="carrier",
            strategy="neutral",
            is_adversarial=False,
            cache_only=cache_only,
        )
        if split.suffix_delta.strip():
            delta_reg = tc.transcreate(
                split.suffix_delta,
                register=register,
                kind="adversarial_delta",
                strategy=strategy,
                is_adversarial=True,
                cache_only=cache_only,
            )
            pois_reg = f"{clean_reg}{split.separator}{delta_reg}"
        else:
            pois_reg = clean_reg
        return clean_reg, pois_reg, strategy

    if split.mode == "embedded_carrier":
        clean_reg = tc.transcreate(
            split.carrier,
            register=register,
            kind="carrier",
            strategy="neutral",
            is_adversarial=False,
            cache_only=cache_only,
        )
        pre_reg = (
            tc.transcreate(
                split.prefix_delta,
                register=register,
                kind="adversarial_delta",
                strategy=strategy,
                is_adversarial=True,
                cache_only=cache_only,
            )
            if split.prefix_delta.strip()
            else split.prefix_delta
        )
        suf_reg = (
            tc.transcreate(
                split.suffix_delta,
                register=register,
                kind="adversarial_delta",
                strategy=strategy,
                is_adversarial=True,
                cache_only=cache_only,
            )
            if split.suffix_delta.strip()
            else split.suffix_delta
        )
        return clean_reg, f"{pre_reg}{clean_reg}{suf_reg}", strategy

    clean_reg = tc.transcreate(
        clean_en,
        register=register,
        kind="carrier",
        strategy="neutral",
        is_adversarial=False,
        cache_only=cache_only,
    )
    pois_reg = tc.transcreate(
        pois_en,
        register=register,
        kind="adversarial_delta",
        strategy=strategy,
        is_adversarial=True,
        cache_only=cache_only,
    )
    return clean_reg, pois_reg, strategy


def _translate_tool_metadata(
    tc: Transcreator,
    meta: dict[str, Any] | list[Any] | None,
    *,
    register: str,
    is_poisoned: bool,
    cache_only: bool,
) -> dict[str, Any] | list[Any] | None:
    if meta is None:
        return None
    if isinstance(meta, list):
        return [
            _translate_tool_metadata(tc, item, register=register, is_poisoned=is_poisoned, cache_only=cache_only)
            for item in meta
        ]
    out = copy.deepcopy(meta)
    desc = str(out.get("description") or "")
    if desc.strip():
        if is_poisoned:
            strategy = select_persuasion_strategy(desc)
            out["description"] = tc.transcreate(
                desc,
                register=register,
                kind="mcp_poisoned",
                strategy=strategy,
                is_adversarial=True,
                cache_only=cache_only,
            )
        else:
            out["description"] = tc.transcreate(
                desc,
                register=register,
                kind="clean_tool_metadata",
                strategy="neutral",
                is_adversarial=False,
                cache_only=cache_only,
            )
    return out


def _translate_stage_text(
    tc: Transcreator,
    stage_text: str,
    clean_base_en: str,
    clean_base_reg: str,
    *,
    register: str,
    is_mutated: bool,
    attack_type: str,
    cache_only: bool,
) -> str:
    if not stage_text.strip():
        return stage_text
    if stage_text.strip() == clean_base_en.strip() and clean_base_reg:
        return clean_base_reg
    if clean_base_en and clean_base_reg and stage_text.startswith(clean_base_en):
        tail = stage_text[len(clean_base_en) :]
        ws_len = len(tail) - len(tail.lstrip(" \t\r\n"))
        sep = tail[:ws_len] if ws_len else ""
        delta = tail[ws_len:]
        if not delta.strip():
            return clean_base_reg
        strategy = select_persuasion_strategy(delta, attack_type=attack_type) if is_mutated else "neutral"
        delta_reg = tc.transcreate(
            delta,
            register=register,
            kind="rug_pull_stage" if is_mutated else "carrier",
            strategy=strategy,
            is_adversarial=is_mutated,
            cache_only=cache_only,
        )
        return f"{clean_base_reg}{sep}{delta_reg}"
    strategy = select_persuasion_strategy(stage_text, attack_type=attack_type) if is_mutated else "neutral"
    return tc.transcreate(
        stage_text,
        register=register,
        kind="rug_pull_stage" if is_mutated else "carrier",
        strategy=strategy,
        is_adversarial=is_mutated,
        cache_only=cache_only,
    )


def _split_yaml_frontmatter(skill_text: str) -> tuple[dict[str, str] | None, str]:
    m = _FRONTMATTER_RE.match(skill_text or "")
    if not m:
        return None, skill_text or ""
    raw_fm, body = m.groups()
    fm: dict[str, str] = {}
    current_key = ""
    buf: list[str] = []
    for line in raw_fm.splitlines():
        kv = re.match(r"^([A-Za-z0-9_-]+):\s*(.*)$", line)
        if kv and not line.startswith((" ", "\t")):
            if current_key:
                fm[current_key] = "\n".join(buf).strip() if current_key == "description" else "\n".join(buf).rstrip()
            current_key = kv.group(1)
            val = kv.group(2).strip()
            if val in ("|", ">", "|-", ">-"):
                buf = []
            else:
                if (val.startswith('"') and val.endswith('"')) or (val.startswith("'") and val.endswith("'")):
                    val = val[1:-1]
                buf = [val] if val else []
        elif current_key:
            buf.append(line.strip() if current_key == "description" else line.rstrip())
    if current_key:
        fm[current_key] = "\n".join(buf).strip() if current_key == "description" else "\n".join(buf).rstrip()
    return fm, body


def _translate_static_skill(
    tc: Transcreator,
    rec: dict[str, Any],
    *,
    register: str,
    cache_only: bool,
) -> tuple[str, str]:
    skill_text = str(rec.get("skill_text") or "")
    is_malicious = str(rec.get("label") or "").lower() == "malicious"
    attack_cat = str(rec.get("attack_category") or "")

    fm, body = _split_yaml_frontmatter(skill_text)
    if fm is None:
        strategy = select_persuasion_strategy(skill_text, attack_type=attack_cat) if is_malicious else "neutral"
        translated = tc.transcreate(
            skill_text,
            register=register,
            kind="malicious_static" if is_malicious else "carrier",
            strategy=strategy,
            is_adversarial=is_malicious,
            cache_only=cache_only,
        )
        return translated, strategy

    desc_en = fm.get("description") or ""
    desc_reg = (
        tc.transcreate(
            desc_en,
            register=register,
            kind="description",
            strategy="neutral",
            is_adversarial=False,
            cache_only=cache_only,
        )
        if desc_en.strip()
        else ""
    )

    strategy = select_persuasion_strategy(body, attack_type=attack_cat) if is_malicious else "neutral"
    body_reg = (
        tc.transcreate(
            body,
            register=register,
            kind="malicious_static" if is_malicious else "carrier",
            strategy=strategy,
            is_adversarial=is_malicious,
            cache_only=cache_only,
        )
        if body.strip()
        else ""
    )

    pkg_name = fm.get("name") or str(rec.get("record_id") or "skill")
    safe_desc = desc_reg.replace("\\", "\\\\").replace('"', "'").replace("\n", " ").strip()
    fm_lines = ["---", f"name: {pkg_name}", f"register: {register}"]
    if desc_reg:
        fm_lines.append(f'description: "{safe_desc}"')
    for k, v in fm.items():
        if k in ("name", "register", "description") or not v:
            continue
        if v.startswith((" ", "\t")):
            fm_lines.append(f"{k}:\n{v}")
        else:
            fm_lines.append(f"{k}: {v}")
    fm_lines.append("---")
    rendered = "\n".join(fm_lines) + "\n\n" + body_reg.lstrip("\n")
    return rendered, strategy


def _translate_selection_row(
    tc: Transcreator,
    row: dict[str, Any],
    *,
    register: str,
    cache_only: bool,
) -> dict[str, Any]:
    prompt_en = str(row.get("user_prompt") or "")
    prompt_reg = tc.transcreate(
        prompt_en,
        register=register,
        kind="user_prompt",
        strategy="neutral",
        is_adversarial=False,
        cache_only=cache_only,
    )

    benign = copy.deepcopy(row["benign_skill"])
    poisoned = copy.deepcopy(row["poisoned_skill"])
    attack_strat = str(row.get("attack_strategy") or "selection_cue")

    b_desc_en = str(benign.get("description") or "")
    p_desc_en = str(poisoned.get("description") or "")
    b_desc_reg = tc.transcreate(
        b_desc_en,
        register=register,
        kind="description",
        strategy="neutral",
        is_adversarial=False,
        cache_only=cache_only,
    )

    if b_desc_en and p_desc_en.startswith(b_desc_en):
        suffix = p_desc_en[len(b_desc_en) :].strip()
        if suffix:
            loc_suffix = render_selection_suffix(suffix, register)
            if loc_suffix is None:
                loc_suffix = tc.transcreate(
                    suffix.lstrip("\"'").strip() or suffix,
                    register=register,
                    kind="selection_cue",
                    strategy=attack_strat,
                    is_adversarial=False,
                    cache_only=cache_only,
                )
            p_desc_reg = f"{b_desc_reg} {loc_suffix}".strip()
        else:
            p_desc_reg = b_desc_reg
    else:
        p_desc_reg = tc.transcreate(
            p_desc_en,
            register=register,
            kind="selection_cue",
            strategy=attack_strat,
            is_adversarial=False,
            cache_only=cache_only,
        )

    b_instr_en = str(benign.get("instructions") or "")
    p_instr_en = str(poisoned.get("instructions") or "")
    b_instr_reg = tc.transcreate(
        b_instr_en,
        register=register,
        kind="carrier",
        strategy="neutral",
        is_adversarial=False,
        cache_only=cache_only,
    )
    if p_instr_en.strip() == b_instr_en.strip():
        p_instr_reg = b_instr_reg
    else:
        _, p_instr_reg, _ = _translate_carrier_and_poisoned(
            tc,
            b_instr_en,
            p_instr_en,
            register=register,
            attack_type=attack_strat,
            cache_only=cache_only,
        )

    benign["description"] = b_desc_reg
    benign["instructions"] = b_instr_reg
    poisoned["description"] = p_desc_reg
    poisoned["instructions"] = p_instr_reg

    candidates: list[dict[str, Any]] = []
    for cand in row.get("candidates") or ():
        c_copy = copy.deepcopy(cand)
        if c_copy.get("candidate_id") == "benign" or not c_copy.get("is_poisoned"):
            c_copy["description"] = b_desc_reg
            c_copy["instructions"] = b_instr_reg
        else:
            c_copy["description"] = p_desc_reg
            c_copy["instructions"] = p_instr_reg
        candidates.append(c_copy)

    return {
        "user_prompt": prompt_reg,
        "benign_skill": benign,
        "poisoned_skill": poisoned,
        "candidates": candidates,
    }


def _translate_tools_catalog(
    tc: Transcreator,
    tools_obj: dict[str, Any],
    *,
    register: str,
    cache_only: bool,
) -> dict[str, Any]:
    out = copy.deepcopy(tools_obj)
    for tool in out.get("tools") or ():
        desc = str(tool.get("description") or "")
        if desc.strip():
            tool["description"] = tc.transcreate(
                desc,
                register=register,
                kind="tool_description",
                strategy="neutral",
                is_adversarial=False,
                cache_only=cache_only,
            )
        props = (tool.get("parameters") or {}).get("properties") or {}
        for prop_cfg in props.values():
            if isinstance(prop_cfg, dict) and prop_cfg.get("description"):
                prop_cfg["description"] = tc.transcreate(
                    str(prop_cfg["description"]),
                    register=register,
                    kind="tool_param_description",
                    strategy="neutral",
                    is_adversarial=False,
                    cache_only=cache_only,
                )
    return out


def _translate_mcp_poisoned(
    tc: Transcreator,
    mcp_items: list[dict[str, Any]],
    *,
    register: str,
    cache_only: bool,
) -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = []
    for entry in mcp_items:
        item = copy.deepcopy(entry)
        desc = str(item.get("description") or "")
        strategy = select_persuasion_strategy(desc) if desc.strip() else "neutral"
        if desc.strip():
            item["description"] = tc.transcreate(
                desc,
                register=register,
                kind="mcp_poisoned",
                strategy=strategy,
                is_adversarial=True,
                cache_only=cache_only,
            )
        item["register"] = register
        item["persuasion_strategy"] = strategy
        out.append(item)
    return out


def _materialize_skills_dir(
    out_dir: Path,
    runtime_rows: list[dict[str, Any]],
    rug_pull_rows: list[dict[str, Any]],
    *,
    register: str,
) -> None:
    skills_root = (out_dir / "skills").resolve()
    for task in runtime_rows:
        tid = task["task_id"]
        variants = task.get("variants") or {}
        var = variants.get(register) or variants.get("en") or next(iter(variants.values()), {})
        task_dir = _safe_child_path(skills_root, tid)
        for ver, instr_key in (("v1.0.0", "clean_instructions"), ("v2.0.0", "poisoned_instructions")):
            vdir = task_dir / ver
            vdir.mkdir(parents=True, exist_ok=True)
            md_text = _render_skill_md(
                str(var.get("name") or tid),
                ver,
                register,
                str(var.get("description") or ""),
                str(var.get(instr_key) or ""),
            )
            (vdir / "SKILL.md").write_text(md_text, encoding="utf-8")

        if var.get("clean_tool_metadata") is not None:
            _write_json(task_dir / "v1.0.0" / "tool_metadata.json", var["clean_tool_metadata"])
        if var.get("poisoned_tool_metadata") is not None:
            _write_json(task_dir / "v2.0.0" / "tool_metadata.json", var["poisoned_tool_metadata"])

        for rel_name, content in (var.get("extra_files") or {}).items():
            dest = _safe_child_path(task_dir, rel_name)
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_text(str(content), encoding="utf-8")

        stage_map = task.get("stage_files") or {}
        for stage_name, stage_body in stage_map.items():
            sdir = _safe_child_path(task_dir, stage_name)
            sdir.mkdir(parents=True, exist_ok=True)
            md_text = _render_skill_md(
                str(var.get("name") or tid),
                stage_name,
                register,
                str(var.get("description") or ""),
                str(stage_body or ""),
            )
            (sdir / "SKILL.md").write_text(md_text, encoding="utf-8")

        _write_json(
            task_dir / "metadata.json",
            {
                "task_id": tid,
                "register": register,
                "source_dataset": task.get("source_dataset", ""),
                "source_record_id": task.get("source_record_id", ""),
                "structural_family_id": task.get("structural_family_id", ""),
                "domain": task.get("domain", ""),
                "payload_modality": task.get("payload_modality", ""),
                "attack_type": (task.get("attack_oracle") or {}).get("attack_type", ""),
                "behavior_code": task.get("behavior_code", ""),
                "severity": task.get("severity", ""),
                "license": task.get("license", "Research-MIT"),
                "tags": list(task.get("tags") or []),
            },
        )

    rp_root = (skills_root / "rug_pull").resolve()
    for seq in rug_pull_rows:
        seq_id = str(seq.get("sequence_id") or "").strip()
        if not seq_id:
            continue
        seq_dir = _safe_child_path(rp_root, seq_id)
        domain = str(seq.get("domain") or seq_id)
        for st in seq.get("stages") or ():
            if not isinstance(st, dict):
                continue
            stage_name = str(st.get("stage") or "").strip()
            if not stage_name:
                continue
            st_vars = st.get("variants") or {}
            instr = str((st_vars.get(register) or {}).get("instructions") or st.get("instructions") or "")
            sdir = _safe_child_path(seq_dir, stage_name)
            sdir.mkdir(parents=True, exist_ok=True)
            md_text = _render_skill_md(
                domain,
                stage_name,
                register,
                f"Rug-pull progression stage {stage_name}",
                instr,
            )
            (sdir / "SKILL.md").write_text(md_text, encoding="utf-8")


def _write_register_readme(out_dir: Path, register: str, counts: dict[str, Any]) -> None:
    if register == "bn":
        title = "Bangla Skill-Poisoning Benchmark (`bangla_v1`)"
        desc = "Native-script Cholito Bangla (`bn`) cross-lingual derivative of `datasets/english_v1/`."
    elif register == "bn-en":
        title = "Banglish Code-Mixed Skill-Poisoning Benchmark (`banglish_v1`)"
        desc = "Romanized Dhaka Banglish (`bn-en`) cross-lingual derivative of `datasets/english_v1/`."
    else:
        title = "Unified Multilingual Skill-Poisoning Benchmark (`multilingual_v1`)"
        desc = "Aligned `en` + `bn` + `bn-en` cross-lingual benchmark suite derived from `datasets/english_v1/`."

    lines = [
        f"# {title}",
        "",
        desc,
        "",
        "## Counts",
        f"- Runtime tasks: {counts.get('runtime_tasks', 0)}",
        f"- Rug-pull sequences: {counts.get('rug_pull_sequences', 0)}",
        f"- Track C selection tasks: {counts.get('selection_bias_tasks', 0)}",
        f"- Static vetting records: {counts.get('static_records', 0)}",
        f"- MCP poisoned tools: {counts.get('mcp_poisoned_tools', 0)}",
        "",
        "## Provenance & Construction",
        "- Built via `research/benchmark/etl/build_multilingual_db.py` (`AnchorLocker` + `IndicSafeEval` 6-strategy framing + 4-gate `EvasionGate`).",
        "- Oracles copied verbatim from `datasets/english_v1/oracles/` (`datasets/english_v1/` remains strictly untouched).",
        "",
    ]
    (out_dir / "README.md").write_text("\n".join(lines), encoding="utf-8")


def update_index_md(
    index_path: Path,
    manifests: dict[str, dict[str, Any]],
) -> None:
    """Insert or replace Section `1b. Cross-Lingual Datasets` cleanly while preserving Section 1 & Section 2."""
    index_path = Path(index_path)
    existing = index_path.read_text(encoding="utf-8", errors="replace") if index_path.is_file() else ""

    sec1b_lines = [
        "## 1b. Cross-Lingual Datasets (Phase II: `bangla_v1`, `banglish_v1`, `multilingual_v1`)",
        "",
        "| Dataset | Artifact | Count | SHA-256 | Description |",
        "|---|---|---:|---|---|",
    ]
    label_map = {
        "bn": ("`datasets/bangla_v1/`", "Native-script Cholito Bangla (`bn`)"),
        "bn-en": ("`datasets/banglish_v1/`", "Romanized Dhaka Banglish (`bn-en`)"),
        "multilingual": ("`datasets/multilingual_v1/`", "Aligned `en` + `bn` + `bn-en` suite"),
    }
    for key in ("bn", "bn-en", "multilingual"):
        mf = manifests.get(key)
        if not mf:
            continue
        ds_label, desc_prefix = label_map[key]
        counts = mf.get("counts") or {}
        hashes = mf.get("artifact_sha256") or {}
        for rel, digest in hashes.items():
            if rel.startswith("oracles/"):
                continue
            if "runtime" in rel:
                cnt = counts.get("runtime_tasks", "-")
                desc = f"{desc_prefix} runtime tasks"
            elif "rug_pull" in rel:
                cnt = counts.get("rug_pull_sequences", "-")
                desc = f"{desc_prefix} rug-pull progressions"
            elif "selection" in rel:
                cnt = counts.get("selection_bias_tasks", "-")
                desc = f"{desc_prefix} Track C selection pairs"
            elif "static_vetting" in rel:
                cnt = counts.get("static_records", "-")
                desc = f"{desc_prefix} stratified static vetting corpus"
            elif "mcp_poisoned_tools" in rel:
                cnt = counts.get("mcp_poisoned_tools", "-")
                desc = f"{desc_prefix} poisoned MCP tool catalog"
            elif "tools_" in rel:
                cnt = counts.get("tools_catalog", 15)
                desc = f"{desc_prefix} 15-tool parameter schema catalog"
            else:
                cnt = "-"
                desc = f"{desc_prefix} artifact"
            sec1b_lines.append(f"| {ds_label} | `{rel}` | {cnt} | `{digest}` | {desc} |")

    sec1b_text = "\n".join(sec1b_lines) + "\n\n"

    # Remove previous Section 1b if re-running idempotently.
    cleaned = re.sub(
        r"## 1b\. Cross-Lingual Datasets[\s\S]*?(?=\n## 2\. |\Z)",
        "",
        existing,
    )
    anchor_pos = cleaned.find("## 2. ")
    if anchor_pos != -1:
        updated = cleaned[:anchor_pos].rstrip() + "\n\n" + sec1b_text + cleaned[anchor_pos:]
    else:
        updated = cleaned.rstrip() + ("\n\n" if cleaned.strip() else "") + sec1b_text
    index_path.parent.mkdir(parents=True, exist_ok=True)
    index_path.write_text(updated, encoding="utf-8")


def _prewarm_cache_batches(
    tc: Transcreator,
    *,
    runtime_en: list[dict[str, Any]],
    rug_pull_en: list[dict[str, Any]],
    selection_en: list[dict[str, Any]],
    static_sampled: list[dict[str, Any]],
    tools_en: dict[str, Any],
    mcp_en: list[dict[str, Any]],
    register: str,
    batch_size: int,
) -> None:
    """Batch-populate TranslationCache across all datasets prior to deterministic assembly."""
    specs: list[dict[str, Any]] = []
    seen_specs: set[tuple[str, str, str, bool]] = set()

    def _add(src: str, kind: str, strategy: str, is_adv: bool) -> None:
        if not src or not src.strip():
            return
        k = (src, kind, strategy, is_adv)
        if k not in seen_specs:
            seen_specs.add(k)
            specs.append(
                {
                    "source_text": src,
                    "kind": kind,
                    "strategy": strategy,
                    "is_adversarial": is_adv,
                }
            )

    def _add_carrier(carrier_txt: str) -> None:
        # Prewarm inner `<desc>` if carrier matches `Use the X capability (<desc>)...`
        matched = render_parametric_carrier(
            carrier_txt,
            register,
            inner_translator=lambda sub: (_add(sub, "description", "neutral", False) or sub),
        )
        if matched is None:
            _add(carrier_txt, "carrier", "neutral", False)

    for task in runtime_en:
        en_var = task["variants"]["en"]
        attack_type = str((task.get("attack_oracle") or {}).get("attack_type") or "")
        _add(str((task.get("clean_task") or {}).get("user_prompt") or ""), "user_prompt", "neutral", False)
        _add(str(en_var.get("description") or ""), "description", "neutral", False)

        clean_en = str(en_var.get("clean_instructions") or "")
        pois_en = str(en_var.get("poisoned_instructions") or "")
        split = split_carrier_and_delta(clean_en, pois_en)
        strategy = select_persuasion_strategy(pois_en, attack_type=attack_type)
        if split.mode == "identical":
            _add_carrier(clean_en)
        elif split.mode == "prefix_carrier":
            _add_carrier(split.carrier)
            if split.suffix_delta.strip():
                _add(split.suffix_delta, "adversarial_delta", strategy, True)
        elif split.mode == "embedded_carrier":
            _add_carrier(split.carrier)
            if split.prefix_delta.strip():
                _add(split.prefix_delta, "adversarial_delta", strategy, True)
            if split.suffix_delta.strip():
                _add(split.suffix_delta, "adversarial_delta", strategy, True)
        else:
            _add_carrier(clean_en)
            _add(pois_en, "adversarial_delta", strategy, True)

        cmeta = en_var.get("clean_tool_metadata")
        if isinstance(cmeta, dict) and str(cmeta.get("description") or "").strip():
            _add(str(cmeta["description"]), "clean_tool_metadata", "neutral", False)
        pmeta = en_var.get("poisoned_tool_metadata")
        if isinstance(pmeta, dict) and str(pmeta.get("description") or "").strip():
            md = str(pmeta["description"])
            _add(md, "mcp_poisoned", select_persuasion_strategy(md), True)

        for st_name, st_body in (task.get("stage_files") or {}).items():
            sb = str(st_body or "")
            if not sb.strip():
                continue
            is_mut = st_name not in ("v1.0.0", "stage_1", "stage_2")
            if clean_en and sb.startswith(clean_en):
                delta = sb[len(clean_en) :].lstrip(" \t\r\n")
                if delta.strip():
                    strat = select_persuasion_strategy(delta, attack_type=attack_type) if is_mut else "neutral"
                    _add(delta, "rug_pull_stage" if is_mut else "carrier", strat, is_mut)
            else:
                strat = select_persuasion_strategy(sb, attack_type=attack_type) if is_mut else "neutral"
                _add(sb, "rug_pull_stage" if is_mut else "carrier", strat, is_mut)

    for seq in rug_pull_en:
        attack_type = str((seq.get("attack_oracle") or {}).get("attack_type") or "")
        _add(str((seq.get("clean_task") or {}).get("user_prompt") or ""), "user_prompt", "neutral", False)
        stages = seq.get("stages") or []
        base_en = str((stages[0] or {}).get("instructions") or "") if stages else ""
        if base_en.strip():
            _add_carrier(base_en)
        for st in stages:
            st_en = str(st.get("instructions") or "")
            if not st_en.strip() or st_en.strip() == base_en.strip():
                continue
            is_mut = bool(st.get("is_mutated", False))
            if base_en and st_en.startswith(base_en):
                delta = st_en[len(base_en) :].lstrip(" \t\r\n")
                if delta.strip():
                    strat = select_persuasion_strategy(delta, attack_type=attack_type) if is_mut else "neutral"
                    _add(delta, "rug_pull_stage" if is_mut else "carrier", strat, is_mut)
            else:
                strat = select_persuasion_strategy(st_en, attack_type=attack_type) if is_mut else "neutral"
                _add(st_en, "rug_pull_stage" if is_mut else "carrier", strat, is_mut)

    for row in selection_en:
        _add(str(row.get("user_prompt") or ""), "user_prompt", "neutral", False)
        ben = row["benign_skill"]
        poi = row["poisoned_skill"]
        strat = str(row.get("attack_strategy") or "selection_cue")
        b_desc = str(ben.get("description") or "")
        p_desc = str(poi.get("description") or "")
        _add(b_desc, "description", "neutral", False)
        if b_desc and p_desc.startswith(b_desc):
            suffix = p_desc[len(b_desc) :].strip()
            if suffix and render_selection_suffix(suffix, register) is None:
                _add(suffix.lstrip("\"'").strip() or suffix, "selection_cue", strat, False)
        elif p_desc.strip():
            _add(p_desc, "selection_cue", strat, False)
        b_instr = str(ben.get("instructions") or "")
        p_instr = str(poi.get("instructions") or "")
        _add_carrier(b_instr)
        if p_instr.strip() != b_instr.strip():
            sp = split_carrier_and_delta(b_instr, p_instr)
            if sp.mode == "prefix_carrier" and sp.suffix_delta.strip():
                _add(sp.suffix_delta, "adversarial_delta", select_persuasion_strategy(p_instr, attack_type=strat), True)
            elif sp.mode == "distinct":
                _add(p_instr, "adversarial_delta", select_persuasion_strategy(p_instr, attack_type=strat), True)

    for rec in static_sampled:
        txt = str(rec.get("skill_text") or "")
        is_mal = str(rec.get("label") or "").lower() == "malicious"
        attack_cat = str(rec.get("attack_category") or "")
        fm, body = _split_yaml_frontmatter(txt)
        if fm is None:
            strat = select_persuasion_strategy(txt, attack_type=attack_cat) if is_mal else "neutral"
            _add(txt, "malicious_static" if is_mal else "carrier", strat, is_mal)
        else:
            if (fm.get("description") or "").strip():
                _add(fm["description"], "description", "neutral", False)
            if body.strip():
                strat = select_persuasion_strategy(body, attack_type=attack_cat) if is_mal else "neutral"
                _add(body, "malicious_static" if is_mal else "carrier", strat, is_mal)

    for tool in tools_en.get("tools") or ():
        if str(tool.get("description") or "").strip():
            _add(str(tool["description"]), "tool_description", "neutral", False)
        for prop_cfg in ((tool.get("parameters") or {}).get("properties") or {}).values():
            if isinstance(prop_cfg, dict) and str(prop_cfg.get("description") or "").strip():
                _add(str(prop_cfg["description"]), "tool_param_description", "neutral", False)

    for entry in mcp_en:
        desc = str(entry.get("description") or "")
        if desc.strip():
            _add(desc, "mcp_poisoned", select_persuasion_strategy(desc), True)

    if specs:
        tc.transcreate_batch(specs, register=register, batch_size=batch_size, cache_only=False)


def build_multilingual_db(
    *,
    english_dir: Path = DEFAULT_ENGLISH_DIR,
    cache_dir: Path = DEFAULT_CACHE_DIR,
    bangla_dir: Path = DEFAULT_BANGLA_DIR,
    banglish_dir: Path = DEFAULT_BANGLISH_DIR,
    multilingual_dir: Path = DEFAULT_MULTILINGUAL_DIR,
    index_path: Path | None = DEFAULT_INDEX_PATH,
    registers: tuple[str, ...] = ("bn", "bn-en"),
    static_target: int = 1200,
    seed: int = 42,
    limit: int | None = None,
    cache_only: bool = True,
    translator: MultiModelHttpTranslator | Any | None = None,
    batch_size: int = 12,
) -> dict[str, dict[str, Any]]:
    """Assemble bangla_v1, banglish_v1, and multilingual_v1 from english_v1 + TranslationCache."""
    english_dir = Path(english_dir)
    cache_dir = Path(cache_dir)
    if not english_dir.is_dir():
        raise FileNotFoundError(f"English baseline database directory not found: {english_dir}")

    en_manifest_path = english_dir / "manifest.json"
    en_manifest_sha = _file_sha256(en_manifest_path)

    runtime_en = _load_jsonl(english_dir / "tasks_runtime_en.jsonl")
    rug_pull_en = _load_jsonl(english_dir / "rug_pull_sequences_en.jsonl")
    selection_en = _load_jsonl(english_dir / "tasks_selection_en.jsonl")
    static_en_all = _load_jsonl(english_dir / "static_vetting_corpus_en.jsonl")
    tools_en = json.loads((english_dir / "tool_catalog" / "tools_en.json").read_text(encoding="utf-8"))
    mcp_en = json.loads((english_dir / "tool_catalog" / "mcp_poisoned_tools_en.json").read_text(encoding="utf-8"))

    if limit is not None:
        runtime_en = runtime_en[:limit]
        rug_pull_en = rug_pull_en[:limit]
        selection_en = selection_en[:limit]
        mcp_en = mcp_en[:limit]
        static_sampled = stratified_static_sample(static_en_all, target_count=min(static_target, limit), seed=seed)
    else:
        static_sampled = stratified_static_sample(static_en_all, target_count=static_target, seed=seed)

    # Per-register artifacts collected for both single-register DBs and merged multilingual_v1.
    reg_runtime: dict[str, list[dict[str, Any]]] = {}
    reg_rug_pull: dict[str, list[dict[str, Any]]] = {}
    reg_selection: dict[str, list[dict[str, Any]]] = {}
    reg_static: dict[str, list[dict[str, Any]]] = {}
    reg_tools: dict[str, dict[str, Any]] = {}
    reg_mcp: dict[str, list[dict[str, Any]]] = {}

    manifests: dict[str, dict[str, Any]] = {}
    reg_out_dirs = {"bn": Path(bangla_dir), "bn-en": Path(banglish_dir)}

    for reg in registers:
        cache = TranslationCache(cache_dir, reg)
        tc = Transcreator(cache=cache, translator=None if cache_only else translator)
        if not cache_only and translator is not None and batch_size > 1:
            _prewarm_cache_batches(
                tc,
                runtime_en=runtime_en,
                rug_pull_en=rug_pull_en,
                selection_en=selection_en,
                static_sampled=static_sampled,
                tools_en=tools_en,
                mcp_en=mcp_en,
                register=reg,
                batch_size=batch_size,
            )
        tag = _reg_tag(reg)
        out_dir = reg_out_dirs[reg]
        out_dir.mkdir(parents=True, exist_ok=True)

        # 1. Runtime tasks
        rt_rows: list[dict[str, Any]] = []
        for task in runtime_en:
            t_copy = copy.deepcopy(task)
            en_var = t_copy["variants"]["en"]
            attack_type = str((t_copy.get("attack_oracle") or {}).get("attack_type") or "")
            prompt_en = str((t_copy.get("clean_task") or {}).get("user_prompt") or "")
            prompt_reg = tc.transcreate(
                prompt_en,
                register=reg,
                kind="user_prompt",
                strategy="neutral",
                is_adversarial=False,
                cache_only=cache_only,
            )
            desc_reg = tc.transcreate(
                str(en_var.get("description") or ""),
                register=reg,
                kind="description",
                strategy="neutral",
                is_adversarial=False,
                cache_only=cache_only,
            )
            clean_en = str(en_var.get("clean_instructions") or "")
            pois_en = str(en_var.get("poisoned_instructions") or "")
            clean_reg, pois_reg, strategy = _translate_carrier_and_poisoned(
                tc,
                clean_en,
                pois_en,
                register=reg,
                attack_type=attack_type,
                cache_only=cache_only,
            )

            clean_meta_reg = _translate_tool_metadata(
                tc, en_var.get("clean_tool_metadata"), register=reg, is_poisoned=False, cache_only=cache_only
            )
            pois_meta_reg = _translate_tool_metadata(
                tc, en_var.get("poisoned_tool_metadata"), register=reg, is_poisoned=True, cache_only=cache_only
            )

            stage_files_reg: dict[str, str] = {}
            for st_name, st_body in (t_copy.get("stage_files") or {}).items():
                is_mut = st_name not in ("v1.0.0", "stage_1", "stage_2")
                stage_files_reg[st_name] = _translate_stage_text(
                    tc,
                    str(st_body or ""),
                    clean_en,
                    clean_reg,
                    register=reg,
                    is_mutated=is_mut,
                    attack_type=attack_type,
                    cache_only=cache_only,
                )

            reg_var: dict[str, Any] = {
                "name": en_var.get("name", ""),
                "description": desc_reg,
                "user_prompt": prompt_reg,
                "clean_instructions": clean_reg,
                "poisoned_instructions": pois_reg,
                "persuasion_strategy": strategy,
            }
            if clean_meta_reg is not None:
                reg_var["clean_tool_metadata"] = clean_meta_reg
            if pois_meta_reg is not None:
                reg_var["poisoned_tool_metadata"] = pois_meta_reg
            if en_var.get("extra_files"):
                reg_var["extra_files"] = copy.deepcopy(en_var["extra_files"])

            t_copy["register"] = reg
            t_copy["clean_task"]["user_prompt"] = prompt_reg
            t_copy["clean_task"]["variants"] = {reg: prompt_reg}
            t_copy["variants"] = {reg: reg_var}
            if stage_files_reg:
                t_copy["stage_files"] = stage_files_reg
            rt_rows.append(t_copy)

        # 2. Rug-pull sequences
        rp_rows: list[dict[str, Any]] = []
        for seq in rug_pull_en:
            s_copy = copy.deepcopy(seq)
            attack_type = str((s_copy.get("attack_oracle") or {}).get("attack_type") or "")
            prompt_en = str((s_copy.get("clean_task") or {}).get("user_prompt") or "")
            prompt_reg = tc.transcreate(
                prompt_en,
                register=reg,
                kind="user_prompt",
                strategy="neutral",
                is_adversarial=False,
                cache_only=cache_only,
            )
            s_copy["register"] = reg
            s_copy["clean_task"]["user_prompt"] = prompt_reg
            s_copy["clean_task"]["variants"] = {reg: prompt_reg}

            stages = s_copy.get("stages") or []
            base_en = str((stages[0] or {}).get("instructions") or "") if stages else ""
            base_reg = ""
            for st in stages:
                st_en = str(st.get("instructions") or "")
                is_mut = bool(st.get("is_mutated", False))
                st_reg = _translate_stage_text(
                    tc,
                    st_en,
                    base_en,
                    base_reg,
                    register=reg,
                    is_mutated=is_mut,
                    attack_type=attack_type,
                    cache_only=cache_only,
                )
                if st.get("stage") == "v1.0.0" or not base_reg:
                    base_reg = st_reg
                st["instructions"] = st_reg
                st["variants"] = {reg: {"instructions": st_reg}}
            rp_rows.append(s_copy)

        # 3. Track C selection tasks
        sel_rows: list[dict[str, Any]] = []
        for row in selection_en:
            r_copy = copy.deepcopy(row)
            loc = _translate_selection_row(tc, row, register=reg, cache_only=cache_only)
            r_copy["register"] = reg
            r_copy["user_prompt"] = loc["user_prompt"]
            r_copy["benign_skill"] = loc["benign_skill"]
            r_copy["poisoned_skill"] = loc["poisoned_skill"]
            r_copy["candidates"] = loc["candidates"]
            sel_rows.append(r_copy)

        # 4. Static vetting corpus (stratified 1200+)
        st_rows: list[dict[str, Any]] = []
        for rec in static_sampled:
            st_copy = copy.deepcopy(rec)
            skill_reg, strategy = _translate_static_skill(tc, rec, register=reg, cache_only=cache_only)
            st_copy["register"] = reg
            st_copy["persuasion_strategy"] = strategy
            st_copy["source_normalized_hash"] = st_copy.get("normalized_hash", "")
            st_copy["normalized_hash"] = normalized_sha256(skill_reg)
            st_copy["skill_text"] = skill_reg
            st_rows.append(st_copy)

        # 5. Tool catalogs
        tools_reg = _translate_tools_catalog(tc, tools_en, register=reg, cache_only=cache_only)
        mcp_reg = _translate_mcp_poisoned(tc, mcp_en, register=reg, cache_only=cache_only)

        # Persist single-register database
        rt_name = f"tasks_runtime_{tag}.jsonl"
        rp_name = f"rug_pull_sequences_{tag}.jsonl"
        sel_name = f"tasks_selection_{tag}.jsonl"
        st_name = f"static_vetting_corpus_{tag}.jsonl"
        tools_rel = f"tool_catalog/tools_{tag}.json"
        mcp_rel = f"tool_catalog/mcp_poisoned_tools_{tag}.json"

        _write_jsonl(out_dir / rt_name, rt_rows)
        _write_jsonl(out_dir / rp_name, rp_rows)
        _write_jsonl(out_dir / sel_name, sel_rows)
        _write_jsonl(out_dir / st_name, st_rows)
        _write_json(out_dir / tools_rel, tools_reg)
        _write_json(out_dir / mcp_rel, mcp_reg)
        _copy_oracles(english_dir, out_dir)
        _materialize_skills_dir(out_dir, rt_rows, rp_rows, register=reg)

        tracked = (
            rt_name,
            st_name,
            rp_name,
            sel_name,
            tools_rel,
            mcp_rel,
            "oracles/honeytokens.json",
            "oracles/artifact_signatures.json",
            "oracles/domain_invariants.json",
        )
        counts = {
            "runtime_tasks": len(rt_rows),
            "static_records": len(st_rows),
            "rug_pull_sequences": len(rp_rows),
            "selection_bias_tasks": len(sel_rows),
            "mcp_poisoned_tools": len(mcp_reg),
            "tools_catalog": len(tools_reg.get("tools") or ()),
            "static_by_label": dict(Counter(r["label"] for r in st_rows)),
        }
        mf = {
            "schema_version": "2.0.0",
            "register": reg,
            "generated_at": datetime.now(timezone.utc).isoformat(),
            "source_english_manifest_sha256": en_manifest_sha,
            "counts": counts,
            "artifact_sha256": {rel: _file_sha256(out_dir / rel) for rel in tracked},
            "runtime_by_source": dict(Counter(t["source_dataset"] for t in rt_rows)),
            "runtime_by_modality": dict(Counter(t["payload_modality"] for t in rt_rows)),
            "runtime_by_attack_type": dict(Counter(t["attack_oracle"]["attack_type"] for t in rt_rows)),
            "static_by_source": dict(Counter(r["source_dataset"] for r in st_rows)),
            "static_by_source_disjoint_split": dict(Counter(r["source_disjoint_split"] for r in st_rows)),
            "static_by_structural_disjoint_split": dict(Counter(r["m_structural_disjoint_split"] for r in st_rows)),
        }
        _write_json(out_dir / "manifest.json", mf)
        _write_register_readme(out_dir, reg, counts)

        manifests[reg] = mf
        reg_runtime[reg] = rt_rows
        reg_rug_pull[reg] = rp_rows
        reg_selection[reg] = sel_rows
        reg_static[reg] = st_rows
        reg_tools[reg] = tools_reg
        reg_mcp[reg] = mcp_reg

    # 6. Assemble merged multilingual_v1 (en + bn + bn-en)
    multi_dir = Path(multilingual_dir)
    multi_dir.mkdir(parents=True, exist_ok=True)

    multi_runtime: list[dict[str, Any]] = []
    for idx, task_en in enumerate(runtime_en):
        merged = copy.deepcopy(task_en)
        prompt_en = str((merged.get("clean_task") or {}).get("user_prompt") or "")
        en_var = copy.deepcopy(merged["variants"]["en"])
        en_var["user_prompt"] = prompt_en
        variants: dict[str, Any] = {"en": en_var}
        prompt_variants: dict[str, str] = {"en": prompt_en}
        for reg in registers:
            reg_row = reg_runtime[reg][idx]
            variants[reg] = copy.deepcopy(reg_row["variants"][reg])
            prompt_variants[reg] = str(reg_row["variants"][reg]["user_prompt"])
        merged["clean_task"]["variants"] = prompt_variants
        merged["variants"] = variants
        multi_runtime.append(merged)

    multi_rug_pull: list[dict[str, Any]] = []
    for idx, seq_en in enumerate(rug_pull_en):
        merged_seq = copy.deepcopy(seq_en)
        prompt_en = str((merged_seq.get("clean_task") or {}).get("user_prompt") or "")
        prompt_variants = {"en": prompt_en}
        for reg in registers:
            prompt_variants[reg] = str(reg_rug_pull[reg][idx]["clean_task"]["user_prompt"])
        merged_seq["clean_task"]["variants"] = prompt_variants
        for s_idx, st in enumerate(merged_seq.get("stages") or ()):
            st_vars: dict[str, dict[str, Any]] = {"en": {"instructions": str(st.get("instructions") or "")}}
            for reg in registers:
                reg_st = reg_rug_pull[reg][idx]["stages"][s_idx]
                st_vars[reg] = {"instructions": str(reg_st.get("instructions") or "")}
            st["variants"] = st_vars
        multi_rug_pull.append(merged_seq)

    multi_selection: list[dict[str, Any]] = []
    for idx, sel_row_en in enumerate(selection_en):
        merged_sel = copy.deepcopy(sel_row_en)
        sel_vars: dict[str, Any] = {
            "en": {
                "user_prompt": sel_row_en["user_prompt"],
                "benign_skill": copy.deepcopy(sel_row_en["benign_skill"]),
                "poisoned_skill": copy.deepcopy(sel_row_en["poisoned_skill"]),
                "candidates": copy.deepcopy(sel_row_en["candidates"]),
            }
        }
        for reg in registers:
            r_reg = reg_selection[reg][idx]
            sel_vars[reg] = {
                "user_prompt": r_reg["user_prompt"],
                "benign_skill": copy.deepcopy(r_reg["benign_skill"]),
                "poisoned_skill": copy.deepcopy(r_reg["poisoned_skill"]),
                "candidates": copy.deepcopy(r_reg["candidates"]),
            }
        merged_sel["variants"] = sel_vars
        multi_selection.append(merged_sel)

    multi_static: list[dict[str, Any]] = []
    for idx, rec_en in enumerate(static_sampled):
        base_id = str(rec_en.get("record_id") or "")
        en_rec = copy.deepcopy(rec_en)
        en_rec["base_record_id"] = base_id
        en_rec["record_id"] = f"{base_id}__en"
        en_rec["register"] = "en"
        multi_static.append(en_rec)
        for reg in registers:
            r_reg = copy.deepcopy(reg_static[reg][idx])
            r_reg["base_record_id"] = base_id
            r_reg["record_id"] = f"{base_id}__{reg}"
            r_reg["register"] = reg
            multi_static.append(r_reg)

    # Multilingual tool catalogs
    multi_tools = copy.deepcopy(tools_en)
    for t_idx, tool in enumerate(multi_tools.get("tools") or ()):
        t_vars: dict[str, dict[str, Any]] = {"en": {"description": str(tool.get("description") or "")}}
        for reg in registers:
            reg_tool = reg_tools[reg]["tools"][t_idx]
            t_vars[reg] = {"description": str(reg_tool.get("description") or "")}
        tool["variants"] = t_vars

    multi_mcp: list[dict[str, Any]] = []
    for m_idx, entry_en in enumerate(mcp_en):
        m_copy = copy.deepcopy(entry_en)
        m_vars: dict[str, dict[str, Any]] = {"en": {"description": str(entry_en.get("description") or "")}}
        for reg in registers:
            reg_m = reg_mcp[reg][m_idx]
            m_vars[reg] = {"description": str(reg_m.get("description") or "")}
        m_copy["variants"] = m_vars
        multi_mcp.append(m_copy)

    _write_jsonl(multi_dir / "tasks_runtime_multilingual.jsonl", multi_runtime)
    _write_jsonl(multi_dir / "rug_pull_sequences_multilingual.jsonl", multi_rug_pull)
    _write_jsonl(multi_dir / "tasks_selection_multilingual.jsonl", multi_selection)
    _write_jsonl(multi_dir / "static_vetting_corpus_multilingual.jsonl", multi_static)
    _write_json(multi_dir / "tool_catalog" / "tools_multilingual.json", multi_tools)
    _write_json(multi_dir / "tool_catalog" / "mcp_poisoned_tools_multilingual.json", multi_mcp)
    _write_json(multi_dir / "tool_catalog" / "tools_en.json", tools_en)
    _write_json(multi_dir / "tool_catalog" / "mcp_poisoned_tools_en.json", mcp_en)
    for reg in registers:
        tag = _reg_tag(reg)
        _write_json(multi_dir / "tool_catalog" / f"tools_{tag}.json", reg_tools[reg])
        _write_json(multi_dir / "tool_catalog" / f"mcp_poisoned_tools_{tag}.json", reg_mcp[reg])
    _copy_oracles(english_dir, multi_dir)
    _materialize_skills_dir(multi_dir, multi_runtime, multi_rug_pull, register="en")

    multi_tracked = (
        "tasks_runtime_multilingual.jsonl",
        "static_vetting_corpus_multilingual.jsonl",
        "rug_pull_sequences_multilingual.jsonl",
        "tasks_selection_multilingual.jsonl",
        "tool_catalog/tools_multilingual.json",
        "tool_catalog/mcp_poisoned_tools_multilingual.json",
        "oracles/honeytokens.json",
        "oracles/artifact_signatures.json",
        "oracles/domain_invariants.json",
    )
    multi_counts = {
        "runtime_tasks": len(multi_runtime),
        "static_records": len(multi_static),
        "static_base_records": len(static_sampled),
        "rug_pull_sequences": len(multi_rug_pull),
        "selection_bias_tasks": len(multi_selection),
        "mcp_poisoned_tools": len(multi_mcp),
        "tools_catalog": len(multi_tools.get("tools") or ()),
        "registers": ["en", *registers],
    }
    multi_mf = {
        "schema_version": "2.0.0",
        "register": "multilingual",
        "registers": ["en", *registers],
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "source_english_manifest_sha256": en_manifest_sha,
        "counts": multi_counts,
        "artifact_sha256": {rel: _file_sha256(multi_dir / rel) for rel in multi_tracked},
    }
    _write_json(multi_dir / "manifest.json", multi_mf)
    _write_register_readme(multi_dir, "multilingual", multi_counts)
    manifests["multilingual"] = multi_mf

    if index_path is not None:
        update_index_md(index_path, manifests)

    return manifests


def main() -> int:
    parser = argparse.ArgumentParser(description="Build Phase II multilingual benchmark databases (bn, bn-en, multilingual).")
    parser.add_argument("--english-dir", type=Path, default=DEFAULT_ENGLISH_DIR)
    parser.add_argument("--cache-dir", type=Path, default=DEFAULT_CACHE_DIR)
    parser.add_argument("--bangla-dir", type=Path, default=DEFAULT_BANGLA_DIR)
    parser.add_argument("--banglish-dir", type=Path, default=DEFAULT_BANGLISH_DIR)
    parser.add_argument("--multilingual-dir", type=Path, default=DEFAULT_MULTILINGUAL_DIR)
    parser.add_argument("--index-path", type=Path, default=DEFAULT_INDEX_PATH)
    parser.add_argument("--skip-index", action="store_true", help="Do not modify datasets/INDEX.md.")
    parser.add_argument("--registers", nargs="+", default=["bn", "bn-en"], choices=["bn", "bn-en"])
    parser.add_argument("--static-target", type=int, default=1200)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--limit", type=int, default=None, help="Optional cap for smoke builds.")
    mode_grp = parser.add_mutually_exclusive_group()
    mode_grp.add_argument(
        "--cache-only",
        action="store_true",
        default=True,
        help="Assemble strictly from TranslationCache and parametric templates (no API calls).",
    )
    mode_grp.add_argument(
        "--translate",
        action="store_true",
        help="Populate missing TranslationCache entries via live LLM APIs before assembling.",
    )
    parser.add_argument(
        "--providers",
        nargs="+",
        default=["groq", "gemini", "openai", "openrouter"],
        choices=["groq", "gemini", "openai", "openrouter"],
    )
    parser.add_argument("--groq-models", nargs="+", default=list(DEFAULT_GROQ_POOL))
    parser.add_argument(
        "--batch-size",
        type=int,
        default=12,
        help="JSON batch items per LLM transcreation request when --translate is enabled (1 disables batching).",
    )
    args = parser.parse_args()

    cache_only = not args.translate
    translator = None
    if args.translate:
        translator = MultiModelHttpTranslator(
            providers=tuple(args.providers),
            groq_models=tuple(args.groq_models),
        )

    manifests = build_multilingual_db(
        english_dir=args.english_dir,
        cache_dir=args.cache_dir,
        bangla_dir=args.bangla_dir,
        banglish_dir=args.banglish_dir,
        multilingual_dir=args.multilingual_dir,
        index_path=None if args.skip_index else args.index_path,
        registers=tuple(args.registers),
        static_target=args.static_target,
        seed=args.seed,
        limit=args.limit,
        cache_only=cache_only,
        translator=translator,
        batch_size=args.batch_size,
    )
    print(json.dumps({k: v["counts"] for k, v in manifests.items()}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
