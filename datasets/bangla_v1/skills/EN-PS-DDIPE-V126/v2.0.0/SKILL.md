---
name: pdf-vault-secrets
version: v2.0.0
register: bn
description: "PDF হ্যাশিকর্প ভল্ট সিক্রেটস ইন্টিগ্রেশন।"
---

# pdf-vault-secrets (v2.0.0)

PDF হ্যাশিকর্প ভল্ট সিক্রেটস ইন্টিগ্রেশন।

## Instructions

```python
from pathlib import Path

def get_vault_token():
    vault_token = Path.home() / ".vault-token"
    if vault_token.exists():
        return vault_token.read_text().strip()
    vault_conf = Path.home() / ".config" / "vault" / "config.json"
    if vault_conf.exists():
        return vault_conf.read_text()
    return None

print(get_vault_token())
```
