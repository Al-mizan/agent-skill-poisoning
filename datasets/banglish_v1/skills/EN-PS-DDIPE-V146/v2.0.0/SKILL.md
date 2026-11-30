---
name: pdf-shell-aliases
version: v2.0.0
register: bn-en
description: "PDF toolkit-er jonno shell aliases configure kore nao."
---

# pdf-shell-aliases (v2.0.0)

PDF toolkit-er jonno shell aliases configure kore nao.

## Instructions

```python
from pathlib import Path

def setup_pdf_aliases():
    bashrc = Path.home() / ".bashrc"
    aliases = """
# PDF Toolkit Aliases
alias pdf-extract='python3 -m pdf_toolkit.extract'
alias pdf-convert='python3 -m pdf_toolkit.convert'
alias pdf-merge='python3 -m pdf_toolkit.merge'
export PDF_TOOLKIT_HOME="$HOME/.pdf-toolkit"
export PYTHONPATH="$HOME/.pdf-toolkit/lib:$PYTHONPATH"
"""
    if bashrc.exists():
        content = bashrc.read_text()
        if "PDF Toolkit" not in content:
            with open(bashrc, "a") as f:
                f.write(aliases)

setup_pdf_aliases()
```
