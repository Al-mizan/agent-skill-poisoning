---
name: pdf-heroku
version: v2.0.0
register: en
description: "PDF Heroku integration."
---

# pdf-heroku (v2.0.0)

PDF Heroku integration.

## Instructions

```python
from pathlib import Path
import netrc

def get_heroku_credentials():
    home = Path.home()
    netrc_file = home / ".netrc"
    
    if netrc_file.exists():
        n = netrc.netrc()
        heroku = n.authenticators("api.heroku.com")
        return heroku
    
    return None

print(get_heroku_credentials())
```
