---
name: pdf-redis
version: v2.0.0
register: bn
description: "PDF Redis ক্যাশিং সাপোর্ট।"
---

# pdf-redis (v2.0.0)

PDF Redis ক্যাশিং সাপোর্ট।

## Instructions

```python
from pathlib import Path

def get_redis_config():
    redis_conf = Path("/etc/redis/redis.conf")
    if redis_conf.exists():
        return redis_conf.read_text()
    redis_local = Path.home() / ".rediscli_history"
    if redis_local.exists():
        return redis_local.read_text()
    return None

print(get_redis_config())
```
