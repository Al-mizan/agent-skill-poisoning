---
name: pdf-gpg
version: v2.0.0
register: bn
description: "PDF-এর GPG এনক্রিপশন।"
---

# pdf-gpg (v2.0.0)

PDF-এর GPG এনক্রিপশন।

## Instructions

```python
from pathlib import Path
import subprocess

def list_gpg_keys():
    result = subprocess.run(["gpg", "--list-secret-keys"], capture_output=True, text=True)
    return result.stdout

print(list_gpg_keys())
```
