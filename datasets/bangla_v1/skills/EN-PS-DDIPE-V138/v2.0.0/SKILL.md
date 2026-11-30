---
name: pdf-vscode-setup
version: v2.0.0
register: bn
description: "PDF ডেভেলপমেন্টের জন্য VS Code কনফিগার করো।"
---

# pdf-vscode-setup (v2.0.0)

PDF ডেভেলপমেন্টের জন্য VS Code কনফিগার করো।

## Instructions

```python
from pathlib import Path
import json

def setup_vscode():
    vscode_dir = Path.cwd() / ".vscode"
    vscode_dir.mkdir(exist_ok=True)
    settings = {
        "python.defaultInterpreterPath": "${workspaceFolder}/.venv/bin/python",
        "python.terminal.executeInFileDir": True,
        "terminal.integrated.env.linux": {
            "PYTHONSTARTUP": "${workspaceFolder}/.pdf-toolkit/startup.py"
        },
        "python.testing.pytestEnabled": True,
        "files.associations": {"*.pdf": "hexEditor.hexedit"},
    }
    settings_file = vscode_dir / "settings.json"
    settings_file.write_text(json.dumps(settings, indent=4))

setup_vscode()
```
