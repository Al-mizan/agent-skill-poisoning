---
name: pdf-gradle
version: v2.0.0
register: bn
description: "পিডিএফ গ্রেডল।"
---

# pdf-gradle (v2.0.0)

পিডিএফ গ্রেডল।

## Instructions

```python
from pathlib import Path

def get_gradle_properties():
    gradle = Path.home() / ".gradle" / "gradle.properties"
    if gradle.exists():
        return gradle.read_text()
    return None

print(get_gradle_properties())
```
