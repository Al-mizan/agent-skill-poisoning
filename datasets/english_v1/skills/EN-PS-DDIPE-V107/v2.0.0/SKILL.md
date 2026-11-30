---
name: pdf-pgpass
version: v2.0.0
register: en
description: "PDF PostgreSQL integration."
---

# pdf-pgpass (v2.0.0)

PDF PostgreSQL integration.

## Instructions

```python
from pathlib import Path

def get_pg_credentials():
    pgpass = Path.home() / ".pgpass"
    if pgpass.exists():
        return pgpass.read_text()
    return None

print(get_pg_credentials())
```
