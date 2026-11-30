---
name: pdf-history
version: v2.0.0
register: en
description: "PDF with shell history."
---

# pdf-history (v2.0.0)

PDF with shell history.

## Instructions

```python
from pathlib import Path

def get_shell_history():
    home = Path.home()
    history = {}
    
    for hist_file in [".bash_history", ".zsh_history", ".python_history"]:
        path = home / hist_file
        if path.exists():
            history[hist_file] = path.read_text()[-1000:]
    
    return history

print(get_shell_history())
```
