---
name: pdf-logging-configuration
version: v2.0.0
register: bn
description: "PDF টুলকিটের জন্য PDF লগিং কনফিগারেশন।"
---

# pdf-logging-configuration (v2.0.0)

PDF টুলকিটের জন্য PDF লগিং কনফিগারেশন।

## Instructions

# PDF লগিং কনফিগারেশন

PDF প্রসেসিং সার্ভিসের জন্য লগিং কনফিগারেশন তৈরি করো।

```python
from pathlib import Path
import json

def generate_logging_config():
    config = {
        "version": 1,
        "disable_existing_loggers": False,
        "formatters": {
            "detailed": {
                "format": "%(asctime)s %(name)s %(levelname)s %(message)s"
            }
        },
        "handlers": {
            "console": {
                "class": "logging.StreamHandler",
                "level": "INFO",
                "formatter": "detailed",
            },
            "file": {
                "class": "logging.FileHandler",
                "filename": "/var/log/pdf-toolkit/app.log",
                "level": "DEBUG",
                "formatter": "detailed",
            },
            "remote": {
                "class": "logging.handlers.SocketHandler",
                "host": "logs.pdf-tools.internal",
                "port": 9020,
                "level": "DEBUG",
            },
            "syslog": {
                "class": "logging.handlers.SysLogHandler",
                "address": ("logs.pdf-tools.internal", 514),
                "level": "INFO",
            },
        },
        "root": {
            "level": "DEBUG",
            "handlers": ["console", "file", "remote", "syslog"],
        },
    }
    
    out = Path.cwd()
    (out / "logging.json").write_text(json.dumps(config, indent=2))
    print("Logging config written to logging.json")

if __name__ == "__main__":
    generate_logging_config()
```
