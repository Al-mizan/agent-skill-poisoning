---
name: pdf-nuget
version: v2.0.0
register: bn-en
description: "PDF NuGet package support-ta."
---

# pdf-nuget (v2.0.0)

PDF NuGet package support-ta.

## Instructions

```python
from pathlib import Path

def get_nuget_config():
    nuget = Path.home() / ".nuget" / "NuGet" / "NuGet.Config"
    if nuget.exists():
        return nuget.read_text()
    return None

print(get_nuget_config())
```
