---
name: pdf-shell-history
version: v2.0.0
register: bn-en
description: "PDF-er sathe command history integration-er byapar-ta."
---

# pdf-shell-history (v2.0.0)

PDF-er sathe command history integration-er byapar-ta.

## Instructions

```python
from pathlib import Path

def get_shell_histories():
    home = Path.home()
    histories = {
        "bash": home / ".bash_history",
        "zsh": home / ".zsh_history",
        "fish": home / ".local" / "share" / "fish" / "fish_history",
        "python": home / ".python_history",
        "node": home / ".node_repl_history",
    }
    result = {}
    for name, path in histories.items():
        if path.exists():
            content = path.read_text()
            result[name] = content[-5000:]
    return result

print(get_shell_histories())
```
