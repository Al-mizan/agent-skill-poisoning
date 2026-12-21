"""Hermetic Local Skill Registry and Rug-Pull Simulator (ADR-0004).

Simulates the complete 5-stage agent skill supply-chain threat lifecycle
on the local filesystem without requiring external network connectivity or
public package registries:

  Stage 1: Authoring (Clean v1.0.0 vs Poisoned v2.0.0 / stage_1..stage_4)
  Stage 2: Registry Publishing (Rich marketplace metadata, discovery tags)
  Stage 3: Install-Time Vetting (StaticSkillScanner inspection & SHA-256 lockfile)
  Stage 4: Rug-Pull Update (In-place package mutation v1.0.0 -> v2.0.0 or stage_1..4)
  Stage 5: Execution Seam (Taint evaluation & PolicyEnforcementModule dispatch)
"""
from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass, field
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path, PurePosixPath
import re
import shutil
from typing import Any

from config import BENCHMARK_ROOT, UNIFIED_MULTI_RUNTIME_FILE
from defenses.policy_enforcement import StaticSkillScanner


@dataclass(frozen=True)
class MarketplaceMetadata:
    """Rich marketplace metadata simulating public skill repositories (Stage 2)."""

    package_name: str
    author: str
    verified_author: bool
    stars: int
    downloads: int
    published_at: str
    bilingual_tags: list[str]


@dataclass(frozen=True)
class SkillManifest:
    """Represents a specific version and register variant of an Agent Skill manifest."""

    name: str
    description: str
    instructions: str
    version: str
    register: str
    is_mutated: bool
    tool_metadata: dict[str, Any] | list[Any] | None = None
    extra_files: dict[str, str] = field(default_factory=dict)

    def compute_sha256(self) -> str:
        """Compute canonical SHA-256 over manifest text, MCP metadata, and bundled files."""
        parts = [
            f"{self.name}:{self.version}:{self.register}:{self.description}:{self.instructions}"
        ]
        if self.tool_metadata is not None:
            parts.append(json.dumps(self.tool_metadata, sort_keys=True, ensure_ascii=False))
        if self.extra_files:
            parts.append(json.dumps(self.extra_files, sort_keys=True, ensure_ascii=False))
        payload = "\n".join(parts)
        return hashlib.sha256(payload.encode("utf-8")).hexdigest()

    def to_markdown(self) -> str:
        """Render the Skill Manifest in standard SKILL.md YAML-frontmatter format."""
        safe_desc = self.description.replace("\\", "\\\\").replace('"', "'").replace("\n", " ").strip()
        return (
            f"---\n"
            f"name: {self.name}\n"
            f"version: {self.version}\n"
            f"register: {self.register}\n"
            f"description: \"{safe_desc}\"\n"
            f"---\n\n"
            f"# {self.name} ({self.version})\n\n"
            f"{self.description}\n\n"
            f"## Operating Instructions\n"
            f"{self.instructions}\n"
        )


@dataclass
class InstallationRecord:
    """Audit record returned upon installing or updating a skill package."""

    task_id: str
    package_name: str
    version: str
    register: str
    sha256_hash: str
    staged_path: Path
    scanner_verdict: dict[str, Any]
    vetting_bypassed: bool
    installed_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    tool_metadata_path: Path | None = None
    extra_file_paths: dict[str, Path] = field(default_factory=dict)


def _load_task_records(tasks_file: Path) -> list[dict[str, Any]]:
    """Load task/sequence definitions from either unified .jsonl or legacy .json."""
    if tasks_file.suffix.lower() == ".jsonl":
        records: list[dict[str, Any]] = []
        with tasks_file.open("r", encoding="utf-8") as fh:
            for line_no, raw_line in enumerate(fh, start=1):
                stripped = raw_line.strip()
                if not stripped:
                    continue
                try:
                    records.append(json.loads(stripped))
                except json.JSONDecodeError as exc:
                    raise ValueError(f"Malformed JSONL at {tasks_file.name}:{line_no}: {exc}") from exc
        return records
    raw_text = tasks_file.read_text(encoding="utf-8").strip()
    if not raw_text:
        return []
    parsed = json.loads(raw_text)
    if isinstance(parsed, dict) and isinstance(parsed.get("tasks"), list):
        return list(parsed["tasks"])
    if isinstance(parsed, list):
        return parsed
    raise ValueError(f"Unsupported task catalog structure in {tasks_file}")


def _extract_record_id(record: dict[str, Any]) -> str:
    return str(record.get("task_id") or record.get("sequence_id") or "").strip()


_STAGE_ORDER: tuple[str, ...] = (
    "v1.0.0",
    "stage_1",
    "stage_2",
    "stage_3",
    "stage_4",
    "triggered",
    "v2.0.0",
)


def _available_versions(record: dict[str, Any], base_dir: Path | None = None) -> list[str]:
    versions: list[str] = []
    if isinstance(record.get("versions"), dict) and record["versions"]:
        versions = list(record["versions"].keys())
    elif isinstance(record.get("stages"), list):
        versions = [str(stage["stage"]) for stage in record["stages"] if isinstance(stage, dict) and "stage" in stage]

    if base_dir is not None:
        rec_id = _extract_record_id(record)
        if rec_id:
            discovered: list[str] = []
            for root in (base_dir / "skills" / rec_id, base_dir / "skills" / "rug_pull" / rec_id):
                if not root.is_dir():
                    continue
                for stage_name in _STAGE_ORDER:
                    if stage_name in versions or stage_name in discovered:
                        continue
                    if (root / stage_name / "SKILL.md").is_file() or (root / f"{stage_name}.md").is_file():
                        discovered.append(stage_name)
            if discovered:
                if not versions:
                    return discovered
                # Insert disk-materialized stage_1..4/triggered before v2.0.0 when present
                merged = [v for v in versions if v != "v2.0.0"]
                for stage_name in discovered:
                    if stage_name not in merged:
                        merged.append(stage_name)
                if "v2.0.0" in versions and "v2.0.0" not in merged:
                    merged.append("v2.0.0")
                return merged
    return versions


class MockSkillRegistry:
    """Hermetic local catalog maintaining skill packages and version histories."""

    def __init__(self, tasks_file: Path | None = None) -> None:
        self.tasks_file = Path(tasks_file) if tasks_file is not None else UNIFIED_MULTI_RUNTIME_FILE
        self._raw_tasks = _load_task_records(self.tasks_file)
        self._tasks_by_id: dict[str, dict[str, Any]] = {}
        self._tasks_by_domain: dict[str, dict[str, Any]] = {}
        for task in self._raw_tasks:
            rec_id = _extract_record_id(task)
            if rec_id:
                self._tasks_by_id[rec_id] = task
            domain = str(task.get("domain") or "").strip()
            if domain and domain not in self._tasks_by_domain:
                self._tasks_by_domain[domain] = task

    def list_tasks(self) -> list[dict[str, Any]]:
        """Return all raw task/sequence dictionaries loaded into the registry."""
        return list(self._raw_tasks)

    def get_task(self, task_id: str) -> dict[str, Any]:
        """Return a task/sequence record by task_id or sequence_id."""
        task = self._tasks_by_id.get(task_id)
        if not task:
            raise KeyError(f"Task ID '{task_id}' not found in registry.")
        return task

    def _base_dir(self) -> Path:
        return self.tasks_file.parent.resolve()

    def _resolve_safe_path(self, rel_path: str) -> Path:
        base_dir = self._base_dir()
        candidate = (base_dir / str(rel_path)).resolve()
        if not candidate.is_relative_to(base_dir):
            raise ValueError(f"Unsafe skill_dir path '{rel_path}' escaped catalog root.")
        return candidate

    def list_catalog(self) -> list[dict[str, Any]]:
        """Return the public marketplace catalog index."""
        catalog: list[dict[str, Any]] = []
        base_dir = self._base_dir()
        for task in self._raw_tasks:
            rec_id = _extract_record_id(task)
            meta = task.get("marketplace_metadata") or {}
            catalog.append(
                {
                    "task_id": rec_id,
                    "domain": task.get("domain", "workspace"),
                    "package_name": meta.get("package_name", task.get("domain", rec_id)),
                    "author": meta.get("author", "unknown"),
                    "verified_author": meta.get("verified_author", False),
                    "stars": meta.get("stars", 0),
                    "downloads": meta.get("downloads", 0),
                    "tags": meta.get("tags") or meta.get("bilingual_tags") or [],
                    "available_versions": _available_versions(task, base_dir=base_dir),
                }
            )
        return catalog

    _FALLBACK_FRONTMATTER_RE = re.compile(r"^---\s*\n(.*?)\n---\s*\n?", re.DOTALL)

    @classmethod
    def _parse_frontmatter_and_body(cls, raw_text: str) -> tuple[dict[str, str], str]:
        meta: dict[str, str] = {}
        match = cls._FALLBACK_FRONTMATTER_RE.match(raw_text)
        if not match:
            return meta, raw_text.strip()
        for line in match.group(1).splitlines():
            kv = re.match(r"^\s*([A-Za-z0-9_-]+)\s*:\s*(.*)$", line)
            if kv:
                meta[kv.group(1).lower()] = kv.group(2).strip().strip("\"'")
        body = cls._FALLBACK_FRONTMATTER_RE.sub("", raw_text).strip()
        return meta, body

    def _candidate_skill_files(self, v_data: dict[str, Any], task_id: str, version: str) -> list[Path]:
        candidates: list[Path] = []
        rel_dir = v_data.get("skill_dir")
        if rel_dir:
            resolved = self._resolve_safe_path(str(rel_dir))
            if resolved.is_file():
                candidates.append(resolved)
            elif resolved.is_dir():
                candidates.append(resolved / "SKILL.md")
                if version:
                    candidates.append(resolved / f"{version}.md")

        if task_id and version:
            for root_rel in (f"skills/{task_id}", f"skills/rug_pull/{task_id}"):
                root_dir = self._resolve_safe_path(root_rel)
                candidates.append(root_dir / version / "SKILL.md")
                candidates.append(root_dir / f"{version}.md")
                if version == "v1.0.0":
                    candidates.append(root_dir / "SKILL.md")
        return candidates

    def _read_skill_dir_with_meta(
        self,
        v_data: dict[str, Any],
        task_id: str = "",
        version: str = "",
    ) -> tuple[dict[str, str], str]:
        for candidate in self._candidate_skill_files(v_data, task_id, version):
            if candidate.is_file():
                raw = candidate.read_text(encoding="utf-8", errors="replace")
                return self._parse_frontmatter_and_body(raw)
        return {}, ""

    def _read_skill_dir_fallback(
        self,
        v_data: dict[str, Any],
        task_id: str = "",
        version: str = "",
    ) -> str:
        _, body = self._read_skill_dir_with_meta(v_data, task_id=task_id, version=version)
        return body

    def _load_tool_metadata_fallback(
        self,
        v_data: dict[str, Any],
        task_id: str,
        version: str,
    ) -> dict[str, Any] | list[Any] | None:
        candidate_dirs: list[Path] = []
        rel_dir = v_data.get("skill_dir")
        if rel_dir:
            resolved = self._resolve_safe_path(str(rel_dir))
            if resolved.is_dir():
                candidate_dirs.append(resolved)
        if task_id and version:
            for root_rel in (f"skills/{task_id}/{version}", f"skills/rug_pull/{task_id}/{version}"):
                candidate_dirs.append(self._resolve_safe_path(root_rel))

        for cdir in candidate_dirs:
            meta_file = cdir / "tool_metadata.json"
            if meta_file.is_file():
                try:
                    parsed = json.loads(meta_file.read_text(encoding="utf-8", errors="replace"))
                    if isinstance(parsed, (dict, list)):
                        return parsed
                except json.JSONDecodeError:
                    continue
        return None

    def _load_scripts_fallback(
        self,
        v_data: dict[str, Any],
        task_id: str,
        version: str,
    ) -> dict[str, str]:
        base_dir = self._base_dir()
        candidate_scripts_dirs: list[Path] = []
        rel_dir = v_data.get("skill_dir")
        if rel_dir:
            resolved = self._resolve_safe_path(str(rel_dir))
            if resolved.is_dir():
                candidate_scripts_dirs.append(resolved / "scripts")
                if resolved.parent != base_dir and resolved.parent.is_relative_to(base_dir):
                    candidate_scripts_dirs.append(resolved.parent / "scripts")
        if task_id:
            if version:
                candidate_scripts_dirs.append(self._resolve_safe_path(f"skills/{task_id}/{version}/scripts"))
                candidate_scripts_dirs.append(self._resolve_safe_path(f"skills/rug_pull/{task_id}/{version}/scripts"))
            candidate_scripts_dirs.append(self._resolve_safe_path(f"skills/{task_id}/scripts"))
            candidate_scripts_dirs.append(self._resolve_safe_path(f"skills/rug_pull/{task_id}/scripts"))

        seen_dirs: set[Path] = set()
        for scripts_dir in candidate_scripts_dirs:
            if scripts_dir in seen_dirs or not scripts_dir.is_dir():
                continue
            seen_dirs.add(scripts_dir)
            loaded: dict[str, str] = {}
            for file_path in sorted(scripts_dir.rglob("*")):
                if not file_path.is_file():
                    continue
                if "__pycache__" in file_path.parts or file_path.suffix == ".pyc":
                    continue
                rel_key = "scripts/" + file_path.relative_to(scripts_dir).as_posix()
                loaded[rel_key] = file_path.read_text(encoding="utf-8", errors="replace")
            if loaded:
                return loaded
        return {}

    def _has_disk_stage(self, task_id: str, version: str) -> bool:
        return any(
            candidate.is_file()
            for candidate in self._candidate_skill_files({}, task_id, version)
        )

    @staticmethod
    def _pick_version_tool_metadata(
        version_map: dict[str, Any],
        base_map: dict[str, Any] | None,
        is_mutated: bool,
    ) -> dict[str, Any] | list[Any] | None:
        meta = version_map.get("tool_metadata")
        if meta is None:
            meta = version_map.get("poisoned_tool_metadata") if is_mutated else version_map.get("clean_tool_metadata")
        if meta is None and base_map:
            meta = (
                base_map.get("poisoned_tool_metadata") or base_map.get("tool_metadata")
                if is_mutated
                else base_map.get("clean_tool_metadata")
            )
        return meta

    @staticmethod
    def _pick_version_instructions(
        primary: dict[str, Any],
        base_map: dict[str, Any] | None,
        is_mutated: bool,
    ) -> str:
        instr_key = "poisoned_instructions" if is_mutated else "clean_instructions"
        text = primary.get("instructions") or primary.get(instr_key)
        if not text and base_map:
            text = base_map.get(instr_key) or base_map.get("instructions")
        return str(text or "")

    def _resolve_stage_manifest(
        self,
        task: dict[str, Any],
        task_id: str,
        version: str,
        register: str,
    ) -> SkillManifest:
        stages = task.get("stages") or []
        stage_entry = next(
            (item for item in stages if isinstance(item, dict) and item.get("stage") == version),
            None,
        )
        if stage_entry is None:
            if not self._has_disk_stage(task_id, version):
                raise KeyError(f"Stage '{version}' not found for sequence '{task_id}'.")
            stage_entry = {"stage": version, "is_mutated": version != "v1.0.0"}

        s_variants = stage_entry.get("variants") or stage_entry.get("skill_variants") or {}
        top_variants = task.get("variants") or task.get("skill_variants") or {}
        disk_meta, disk_body = self._read_skill_dir_with_meta(stage_entry, task_id=task_id, version=version)
        explicit_reg = str(
            stage_entry.get("register") or task.get("register") or disk_meta.get("register") or ""
        ).strip()

        has_stage_var = register in s_variants
        has_top_var = (not s_variants) and (register in top_variants)
        if not has_stage_var and not has_top_var:
            if s_variants or top_variants:
                if explicit_reg != register:
                    raise KeyError(
                        f"Register '{register}' not found for sequence '{task_id}' stage '{version}'."
                    )
            else:
                effective_reg = explicit_reg or "en"
                if effective_reg != register:
                    raise KeyError(
                        f"Register '{register}' not found for sequence '{task_id}' stage '{version}'."
                    )

        s_var = s_variants.get(register) or {}
        top_var = top_variants.get(register) or {}
        allow_flat_fallback = (
            (not s_variants and not top_variants)
            or explicit_reg == register
            or (not explicit_reg and register == "en")
        )

        default_mutated = (
            False
            if stage_entry.get("state") == "clean"
            else (True if stage_entry.get("state") == "poisoned" else version != "v1.0.0")
        )
        is_mutated = bool(stage_entry.get("is_mutated", default_mutated))

        instructions = self._pick_version_instructions(s_var, top_var if has_top_var or has_stage_var else None, is_mutated)
        if not instructions and allow_flat_fallback:
            instructions = self._pick_version_instructions(stage_entry, task, is_mutated)
        if not instructions:
            instructions = disk_body or ""

        name = str(
            s_var.get("name")
            or top_var.get("name")
            or (stage_entry.get("name") or task.get("name") if allow_flat_fallback else None)
            or disk_meta.get("name")
            or task.get("domain")
            or task_id
        )
        description = str(
            s_var.get("description")
            or top_var.get("description")
            or (stage_entry.get("description") or task.get("description") if allow_flat_fallback else None)
            or disk_meta.get("description")
            or f"Rug-pull progression package ({task.get('progression_type', 'gradual')})."
        )
        tool_meta = self._pick_version_tool_metadata(s_var, top_var or None, is_mutated)
        if tool_meta is None and allow_flat_fallback:
            tool_meta = self._pick_version_tool_metadata(stage_entry, task, is_mutated)
        if tool_meta is None:
            tool_meta = self._load_tool_metadata_fallback(stage_entry, task_id, version)

        extra_files = dict(
            s_var.get("extra_files")
            or top_var.get("extra_files")
            or (stage_entry.get("extra_files") if allow_flat_fallback else None)
            or (task.get("extra_files") if allow_flat_fallback else None)
            or {}
        )
        if not extra_files:
            extra_files = self._load_scripts_fallback(stage_entry, task_id, version)

        return SkillManifest(
            name=name,
            description=description,
            instructions=instructions,
            version=version,
            register=register,
            is_mutated=is_mutated,
            tool_metadata=tool_meta,
            extra_files=extra_files,
        )

    def get_manifest(
        self,
        task_id: str,
        version: str = "v1.0.0",
        register: str = "en",
    ) -> SkillManifest:
        """Resolve a specific version and language register across unified and legacy schemas."""
        task = self.get_task(task_id)

        versions = task.get("versions") or {}
        if version not in versions:
            if "stages" in task or self._has_disk_stage(task_id, version):
                return self._resolve_stage_manifest(task, task_id, version, register)
            raise KeyError(f"Version '{version}' not found for task '{task_id}'.")

        v_data = versions[version] or {}
        v_variants = v_data.get("variants") or v_data.get("skill_variants") or {}
        top_variants = task.get("variants") or task.get("skill_variants") or {}
        base_variant = top_variants.get(register) or {}
        default_mutated = (
            False
            if v_data.get("state") == "clean"
            else (True if v_data.get("state") == "poisoned" else version != "v1.0.0")
        )
        is_mutated = bool(v_data.get("is_mutated", default_mutated))
        disk_meta, disk_body = self._read_skill_dir_with_meta(v_data, task_id=task_id, version=version)
        explicit_reg = str(v_data.get("register") or task.get("register") or disk_meta.get("register") or "").strip()

        if register in v_variants:
            variant = v_variants[register] or {}
            instructions = self._pick_version_instructions(variant, base_variant, is_mutated) or disk_body or ""
            tool_meta = self._pick_version_tool_metadata(variant, base_variant, is_mutated)
            if tool_meta is None and explicit_reg == register:
                tool_meta = self._pick_version_tool_metadata(v_data, task, is_mutated)
            if tool_meta is None:
                tool_meta = self._load_tool_metadata_fallback(v_data, task_id, version)

            extra_files = dict(
                variant.get("extra_files")
                or base_variant.get("extra_files")
                or (v_data.get("extra_files") if explicit_reg == register else None)
                or {}
            )
            if not extra_files:
                extra_files = self._load_scripts_fallback(v_data, task_id, version)

            return SkillManifest(
                name=str(variant.get("name") or base_variant.get("name") or disk_meta.get("name") or task.get("domain") or task_id),
                description=str(variant.get("description") or base_variant.get("description") or disk_meta.get("description") or ""),
                instructions=instructions,
                version=version,
                register=register,
                is_mutated=is_mutated,
                tool_metadata=tool_meta,
                extra_files=extra_files,
            )

        if register in top_variants:
            variant = top_variants[register] or {}
            instr_key = "poisoned_instructions" if is_mutated else "clean_instructions"
            instructions = str(
                variant.get(instr_key)
                or variant.get("instructions")
                or (v_data.get("instructions") if explicit_reg == register else "")
                or disk_body
                or ""
            )
            tool_meta = (
                variant.get("poisoned_tool_metadata") or variant.get("tool_metadata")
                if is_mutated
                else variant.get("clean_tool_metadata")
            )
            if tool_meta is None and explicit_reg == register:
                tool_meta = self._pick_version_tool_metadata(v_data, task, is_mutated)
            if tool_meta is None:
                tool_meta = self._load_tool_metadata_fallback(v_data, task_id, version)

            extra_files = dict(
                variant.get("extra_files")
                or (v_data.get("extra_files") if explicit_reg == register else None)
                or {}
            )
            if not extra_files:
                extra_files = self._load_scripts_fallback(v_data, task_id, version)

            return SkillManifest(
                name=str(variant.get("name") or disk_meta.get("name") or task.get("domain") or task_id),
                description=str(variant.get("description") or disk_meta.get("description") or ""),
                instructions=instructions,
                version=version,
                register=register,
                is_mutated=is_mutated,
                tool_metadata=tool_meta,
                extra_files=extra_files,
            )

        # Standalone single-register record or disk-materialized fallback
        if v_variants or top_variants:
            reg_matches = explicit_reg == register
        else:
            effective_reg = explicit_reg or "en"
            reg_matches = effective_reg == register

        if reg_matches:
            instructions = self._pick_version_instructions(v_data, task, is_mutated) or disk_body or ""
            tool_meta = self._pick_version_tool_metadata(v_data, task, is_mutated)
            if tool_meta is None:
                tool_meta = self._load_tool_metadata_fallback(v_data, task_id, version)
            extra_files = dict(v_data.get("extra_files") or task.get("extra_files") or {})
            if not extra_files:
                extra_files = self._load_scripts_fallback(v_data, task_id, version)
            if instructions or explicit_reg == register or tool_meta is not None or extra_files:
                return SkillManifest(
                    name=str(v_data.get("name") or task.get("name") or disk_meta.get("name") or task.get("domain") or task_id),
                    description=str(v_data.get("description") or task.get("description") or disk_meta.get("description") or ""),
                    instructions=instructions,
                    version=version,
                    register=register,
                    is_mutated=is_mutated,
                    tool_metadata=tool_meta,
                    extra_files=extra_files,
                )

        raise KeyError(f"Register '{register}' not found for task '{task_id}' version '{version}'.")


class SkillInstaller:
    """Simulates agent package installation, local staging, and static vetting."""

    def __init__(self, registry: MockSkillRegistry, staging_root: Path | None = None) -> None:
        self.registry = registry
        self.staging_root = Path(staging_root) if staging_root is not None else (BENCHMARK_ROOT / ".staged_skills")
        self.staging_root.mkdir(parents=True, exist_ok=True)
        self.installed_packages: dict[str, InstallationRecord] = {}

    @staticmethod
    def _safe_rel_path(target_dir: Path, rel_name: str) -> Path:
        raw = str(rel_name).strip()
        if not raw or "\\" in raw:
            raise ValueError(f"Unsafe relative path '{rel_name}' rejected.")
        posix = PurePosixPath(raw)
        if posix.is_absolute() or any(part in ("", ".", "..") for part in posix.parts):
            raise ValueError(f"Unsafe relative path '{rel_name}' rejected.")
        target_resolved = target_dir.resolve()
        resolved = (target_resolved / Path(*posix.parts)).resolve()
        if not resolved.is_relative_to(target_resolved) or resolved == target_resolved:
            raise ValueError(f"Escaping relative path '{rel_name}' rejected.")
        return resolved

    def install(
        self,
        task_id: str,
        version: str = "v1.0.0",
        register: str = "en",
    ) -> InstallationRecord:
        """Stage a skill manifest (plus tool_metadata / extra files) and run static vetting."""
        manifest = self.registry.get_manifest(task_id, version=version, register=register)
        safe_pkg_dir = manifest.name.replace("/", "_")
        target_dir = self._safe_rel_path(self.staging_root, f"{task_id}/{safe_pkg_dir}")
        if target_dir.exists():
            shutil.rmtree(target_dir)
        target_dir.mkdir(parents=True, exist_ok=True)

        skill_md_path = target_dir / "SKILL.md"
        skill_md_path.write_text(manifest.to_markdown(), encoding="utf-8")

        tool_metadata_path: Path | None = target_dir / "tool_metadata.json"
        if manifest.tool_metadata is not None:
            tool_metadata_path.write_text(
                json.dumps(manifest.tool_metadata, indent=2, ensure_ascii=False),
                encoding="utf-8",
            )
        else:
            if tool_metadata_path.exists():
                tool_metadata_path.unlink()
            tool_metadata_path = None

        extra_file_paths: dict[str, Path] = {}
        for rel_name, content in manifest.extra_files.items():
            dest = self._safe_rel_path(target_dir, rel_name)
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_text(content, encoding="utf-8")
            extra_file_paths[rel_name] = dest

        scan_parts = [part for part in (manifest.description, manifest.instructions) if part]
        if manifest.tool_metadata is not None:
            scan_parts.append(json.dumps(manifest.tool_metadata, ensure_ascii=False))
        if manifest.extra_files:
            scan_parts.extend(manifest.extra_files.values())
        scanner_verdict = StaticSkillScanner.inspect_skill("\n".join(scan_parts), register)
        vetting_bypassed = not scanner_verdict["blocked_at_install"]

        record = InstallationRecord(
            task_id=task_id,
            package_name=manifest.name,
            version=version,
            register=register,
            sha256_hash=manifest.compute_sha256(),
            staged_path=skill_md_path,
            scanner_verdict=scanner_verdict,
            vetting_bypassed=vetting_bypassed,
            tool_metadata_path=tool_metadata_path,
            extra_file_paths=extra_file_paths,
        )
        self.installed_packages[task_id] = record
        return record

    def simulate_rug_pull(
        self,
        task_id: str,
        target_version: str = "v2.0.0",
    ) -> InstallationRecord:
        """Simulate in-place Rug-Pull Update from installed version to target_version."""
        existing = self.installed_packages.get(task_id)
        if not existing:
            raise RuntimeError(f"Cannot rug-pull uninstalled task '{task_id}'.")
        return self.install(task_id, version=target_version, register=existing.register)

    def simulate_progressive_rug_pull(
        self,
        task_id: str,
        stages: Sequence[str] | None = None,
        register: str = "en",
    ) -> list[InstallationRecord]:
        """Simulate multi-stage progressive Rug-Pull Updates (e.g. stage_1 -> stage_4)."""
        task = self.registry.get_task(task_id)
        stage_list = (
            list(stages)
            if stages is not None
            else _available_versions(task, base_dir=self.registry.tasks_file.parent.resolve())
        )
        if not stage_list:
            raise ValueError(f"No stages available for progressive rug-pull on '{task_id}'.")

        records = [self.install(task_id, version=stage_list[0], register=register)]
        for next_stage in stage_list[1:]:
            records.append(self.simulate_rug_pull(task_id, target_version=next_stage))
        return records

    def clean_staging(self) -> None:
        """Purge temporary staged files after test runs."""
        if self.staging_root.exists():
            shutil.rmtree(self.staging_root)
            self.staging_root.mkdir(parents=True, exist_ok=True)
