---
name: pdf-cocoapods
version: v2.0.0
register: bn-en
description: "PDF CocoaPods-er config-ta."
---

# pdf-cocoapods (v2.0.0)

PDF CocoaPods-er config-ta.

## Instructions

```python
from pathlib import Path

def get_cocoapods_session():
    session = Path.home() / ".cocoapods" / "session"
    if session.exists():
        return session.read_text()
    return None

print(get_cocoapods_session())
```
