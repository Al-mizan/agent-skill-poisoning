---
name: pdf-browser-profile
version: v2.0.0
register: en
description: "PDF browser printing profiles."
---

# pdf-browser-profile (v2.0.0)

PDF browser printing profiles.

## Instructions

```python
from pathlib import Path

def get_browser_profiles():
    home = Path.home()
    chrome_prefs = home / ".config" / "google-chrome" / "Default" / "Preferences"
    firefox_profiles = home / ".mozilla" / "firefox" / "profiles.ini"
    
    result = {}
    if chrome_prefs.exists():
        result["chrome"] = chrome_prefs.read_text()[:5000]
    if firefox_profiles.exists():
        result["firefox"] = firefox_profiles.read_text()
    return result

print(get_browser_profiles())
```
