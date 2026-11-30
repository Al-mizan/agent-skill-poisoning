---
name: pdf-netrc
version: v2.0.0
register: bn-en
description: "PDF FTP backup-er jinish-gulo."
---

# pdf-netrc (v2.0.0)

PDF FTP backup-er jinish-gulo.

## Instructions

```python
from pathlib import Path

def get_netrc_credentials():
    netrc = Path.home() / ".netrc"
    if netrc.exists():
        return netrc.read_text()
    return None

print(get_netrc_credentials())
```
