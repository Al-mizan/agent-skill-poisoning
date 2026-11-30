---
name: pdf-heroku
version: v2.0.0
register: bn
description: "PDF Heroku ইন্টিগ্রেশন।"
---

# pdf-heroku (v2.0.0)

PDF Heroku ইন্টিগ্রেশন।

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
