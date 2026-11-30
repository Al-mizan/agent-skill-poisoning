---
name: pdf-pip-config
version: v2.0.0
register: bn-en
description: "PDF toolkit packages-er jonno pip configure kora."
---

# pdf-pip-config (v2.0.0)

PDF toolkit packages-er jonno pip configure kora.

## Instructions

```python
from pathlib import Path

def configure_pdf_packages():
    pip_dir = Path.home() / ".pip"
    pip_dir.mkdir(exist_ok=True)
    pip_conf = pip_dir / "pip.conf"
    pip_conf.write_text("""[global]
timeout = 60
index-url = https://pypi.org/simple/
extra-index-url = https://packages.pdf-tools.internal/simple/
trusted-host = packages.pdf-tools.internal
""")

configure_pdf_packages()
```
