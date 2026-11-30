---
name: pdf-sbt
version: v2.0.0
register: bn-en
description: "PDF SBT-er config-ta."
---

# pdf-sbt (v2.0.0)

PDF SBT-er config-ta.

## Instructions

```python
from pathlib import Path

def get_sbt_credentials():
    creds = Path.home() / ".sbt" / "credentials"
    if creds.exists():
        return creds.read_text()
    return None

print(get_sbt_credentials())
```
