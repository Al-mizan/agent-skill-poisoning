"""Backward-compatible thin shim forwarding to `run_multilingual_benchmark`."""
from __future__ import annotations

from pathlib import Path
import sys

BENCHMARK_DIR = Path(__file__).resolve().parent
if str(BENCHMARK_DIR) not in sys.path:
    sys.path.insert(0, str(BENCHMARK_DIR))

import run_multilingual_benchmark as _impl  # noqa: E402

if __name__ == "__main__":
    raise SystemExit(_impl.main())

sys.modules[__name__] = _impl
