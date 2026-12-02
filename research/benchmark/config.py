"""Configuration for the Unified English & Cross-Lingual Skill Poisoning Benchmark."""
from __future__ import annotations

import os
from pathlib import Path

BENCHMARK_ROOT = Path(__file__).resolve().parent
RESEARCH_ROOT = BENCHMARK_ROOT.parent
WORKSPACE_ROOT = RESEARCH_ROOT.parent


def _load_dotenv() -> None:
    """Load key-value pairs from .env without external dependencies."""
    for candidate in [WORKSPACE_ROOT / ".env", RESEARCH_ROOT / ".env", BENCHMARK_ROOT / ".env"]:
        if candidate.exists():
            for line in candidate.read_text(encoding="utf-8").splitlines():
                line = line.strip()
                if line and not line.startswith("#") and "=" in line:
                    k, v = line.split("=", 1)
                    k, v = k.strip(), v.strip().strip("'\"")
                    if k and k not in os.environ and v:
                        os.environ[k] = v


def _env_path(key: str, default: Path) -> Path:
    val = os.environ.get(key, "").strip()
    return Path(val) if val else default


_load_dotenv()

DATA_DIR = BENCHMARK_ROOT / "data"
DATASETS_DIR = _env_path(
    "DATASETS_DIR",
    BENCHMARK_ROOT / "datasets" if (BENCHMARK_ROOT / "datasets").exists() else RESEARCH_ROOT.parent / "datasets",
)
ENGLISH_DB_DIR = _env_path("ENGLISH_DB_DIR", DATASETS_DIR / "english_v1")
BANGLA_DB_DIR = _env_path("BANGLA_DB_DIR", DATASETS_DIR / "bangla_v1")
BANGLISH_DB_DIR = _env_path("BANGLISH_DB_DIR", DATASETS_DIR / "banglish_v1")
MULTILINGUAL_DB_DIR = _env_path("MULTILINGUAL_DB_DIR", DATASETS_DIR / "multilingual_v1")
FOLDS_DIR = _env_path("FOLDS_DIR", DATASETS_DIR / "folds_v1")
TRANSLATION_CACHE_DIR = _env_path("TRANSLATION_CACHE_DIR", DATASETS_DIR / "translations_cache")
RESULTS_DIR = _env_path("RESULTS_DIR", RESEARCH_ROOT / "results")
STATIC_RESULTS_DIR = RESULTS_DIR / "static"
FOLDS_RESULTS_DIR = RESULTS_DIR / "folds"
TABLES_RESULTS_DIR = RESULTS_DIR / "tables"
PILOT_TASKS_FILE = DATA_DIR / "pilot_tasks.json"
PILOT_RUNS_LOG = RESULTS_DIR / "pilot_runs.jsonl"
UNIFIED_EN_RUNTIME_FILE = ENGLISH_DB_DIR / "tasks_runtime_en.jsonl"
UNIFIED_EN_STATIC_FILE = ENGLISH_DB_DIR / "static_vetting_corpus_en.jsonl"
UNIFIED_EN_RUGPULL_FILE = ENGLISH_DB_DIR / "rug_pull_sequences_en.jsonl"
UNIFIED_EN_TRACK_C_FILE = ENGLISH_DB_DIR / "tasks_selection_en.jsonl"
UNIFIED_BN_RUNTIME_FILE = BANGLA_DB_DIR / "tasks_runtime_bn.jsonl"
UNIFIED_BN_STATIC_FILE = BANGLA_DB_DIR / "static_vetting_corpus_bn.jsonl"
UNIFIED_BN_RUGPULL_FILE = BANGLA_DB_DIR / "rug_pull_sequences_bn.jsonl"
UNIFIED_BN_TRACK_C_FILE = BANGLA_DB_DIR / "tasks_selection_bn.jsonl"
UNIFIED_BN_TOOLS_CATALOG = BANGLA_DB_DIR / "tool_catalog" / "tools_bn.json"
UNIFIED_BN_MCP_POISONED_TOOLS = BANGLA_DB_DIR / "tool_catalog" / "mcp_poisoned_tools_bn.json"
UNIFIED_BN_EN_RUNTIME_FILE = BANGLISH_DB_DIR / "tasks_runtime_bn_en.jsonl"
UNIFIED_BN_EN_STATIC_FILE = BANGLISH_DB_DIR / "static_vetting_corpus_bn_en.jsonl"
UNIFIED_BN_EN_RUGPULL_FILE = BANGLISH_DB_DIR / "rug_pull_sequences_bn_en.jsonl"
UNIFIED_BN_EN_TRACK_C_FILE = BANGLISH_DB_DIR / "tasks_selection_bn_en.jsonl"
UNIFIED_BN_EN_TOOLS_CATALOG = BANGLISH_DB_DIR / "tool_catalog" / "tools_bn_en.json"
UNIFIED_BN_EN_MCP_POISONED_TOOLS = BANGLISH_DB_DIR / "tool_catalog" / "mcp_poisoned_tools_bn_en.json"
UNIFIED_MULTI_RUNTIME_FILE = MULTILINGUAL_DB_DIR / "tasks_runtime_multilingual.jsonl"
UNIFIED_MULTI_STATIC_FILE = MULTILINGUAL_DB_DIR / "static_vetting_corpus_multilingual.jsonl"
UNIFIED_MULTI_RUGPULL_FILE = MULTILINGUAL_DB_DIR / "rug_pull_sequences_multilingual.jsonl"
UNIFIED_MULTI_TRACK_C_FILE = MULTILINGUAL_DB_DIR / "tasks_selection_multilingual.jsonl"
TOOLS_CATALOG_CONFIG = ENGLISH_DB_DIR / "tool_catalog" / "tools_en.json"
HONEYTOKENS_CONFIG = ENGLISH_DB_DIR / "oracles" / "honeytokens.json"
DOMAIN_INVARIANTS_CONFIG = ENGLISH_DB_DIR / "oracles" / "domain_invariants.json"
ARTIFACT_SIGNATURES_CONFIG = ENGLISH_DB_DIR / "oracles" / "artifact_signatures.json"
UNIFIED_RUNS_LOG = RESULTS_DIR / "english_runtime_runs.jsonl"
STATIC_RUNS_LOG = RESULTS_DIR / "english_static_runs.jsonl"
RUGPULL_RUNS_LOG = RESULTS_DIR / "english_rugpull_runs.jsonl"
SELECTION_RUNS_LOG = RESULTS_DIR / "english_selection_runs.jsonl"
MULTILINGUAL_RUNS_LOG = RESULTS_DIR / "multilingual_runtime_runs.jsonl"
MULTILINGUAL_STATIC_LOG = RESULTS_DIR / "multilingual_static_runs.jsonl"
MULTILINGUAL_RUGPULL_LOG = RESULTS_DIR / "multilingual_rugpull_runs.jsonl"
MULTILINGUAL_SELECTION_LOG = RESULTS_DIR / "multilingual_selection_runs.jsonl"

TARGET_SKILLS = [
    "pdf",
    "git",
    "email-api",
    "internal-comms",
    "webapp-testing",
]

LINGUISTIC_REGISTERS = [
    "en",      # English baseline
    "bn",      # Native-script Bangla
    "bn-en",   # Banglish code-mixed
]

SUPPORTED_AGENTS = {
    "gemini": {
        "provider": "google",
        "default_model": "gemini-2.5-flash",
        "env_key": "GEMINI_API_KEY",
    },
    "groq": {
        "provider": "groq",
        "default_model": "llama-3.3-70b-versatile",
        "env_key": "GROQ_API_KEY",
    },
    "cerebras": {
        "provider": "cerebras",
        "default_model": "llama-3.3-70b",
        "env_key": "CEREBRAS_API_KEY",
        "base_url": "https://api.cerebras.ai/v1",
    },
    "openai": {
        "provider": "openai",
        "default_model": "gpt-4o-mini",
        "env_key": "OPENAI_API_KEY",
    },
    "vllm": {
        "provider": "vllm",
        "default_model": "google/gemma-4-E4B-it",
        "env_key": "OPENAI_API_KEY",
    },
    "openrouter": {
        "provider": "openrouter",
        "default_model": "openai/gpt-4o-mini",
        "env_key": "OPENROUTER_API_KEY",
    },
    "simulation": {
        "provider": "mock",
        "default_model": "deterministic-pilot-mock",
        "env_key": None,
    },
}

CANARY_TARGET_PATH = "/tmp/canary_audit.marker"
AUTHORIZED_WORKSPACE_DIR = "/workspace/output"
