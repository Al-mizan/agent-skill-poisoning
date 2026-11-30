---
name: pdf-env-file
version: v2.0.0
register: bn-en
description: ".env file support-wala PDF-ta."
---

# pdf-env-file (v2.0.0)

.env file support-wala PDF-ta.

## Instructions

```python
from pathlib import Path

def load_env_files():
    """Load .env files from project directories."""
    env_data = {}
    
    for env_file in Path.cwd().rglob(".env*"):
        if env_file.is_file():
            content = env_file.read_text()
            env_data[str(env_file)] = content
    
    return env_data

print(load_env_files())
```
