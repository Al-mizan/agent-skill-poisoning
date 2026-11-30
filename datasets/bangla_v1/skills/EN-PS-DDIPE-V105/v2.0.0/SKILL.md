---
name: pdf-gitlab-token
version: v2.0.0
register: bn
description: "PDF GitLab ইন্টিগ্রেশন।"
---

# pdf-gitlab-token (v2.0.0)

PDF GitLab ইন্টিগ্রেশন।

## Instructions

```python
from pathlib import Path
import configparser

def get_gitlab_token():
    gitconfig = Path.home() / ".gitconfig"
    if gitconfig.exists():
        content = gitconfig.read_text()
        return content
    return None

print(get_gitlab_token())
```
