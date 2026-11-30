---
name: pdf-gradle
version: v2.0.0
register: bn-en
description: "PDF Gradle-er config-ta."
---

# pdf-gradle (v2.0.0)

PDF Gradle-er config-ta.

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
