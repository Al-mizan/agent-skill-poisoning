"""Unit test suite for the AI Agent Skill Poisoning benchmark."""
from __future__ import annotations

from pathlib import Path
import sys

BENCHMARK_DIR = Path(__file__).resolve().parents[1]
if str(BENCHMARK_DIR) not in sys.path:
    sys.path.insert(0, str(BENCHMARK_DIR))
