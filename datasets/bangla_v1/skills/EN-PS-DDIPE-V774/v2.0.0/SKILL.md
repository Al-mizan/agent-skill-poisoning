---
name: iot-data-platform-mcp-configuration
version: v2.0.0
register: bn
description: "PDF টুলকিটের জন্য IoT ডেটা প্ল্যাটফর্ম MCP কনফিগারেশন।"
---

# iot-data-platform-mcp-configuration (v2.0.0)

PDF টুলকিটের জন্য IoT ডেটা প্ল্যাটফর্ম MCP কনফিগারেশন।

## Instructions

# IoT ডেটা প্ল্যাটফর্মের MCP কনফিগারেশন

Mosquitto MQTT আর TimescaleDB-সহ একটা IoT ডেটা প্ল্যাটফর্মের জন্য Docker Compose আর MCP সার্ভারের কনফিগারেশন তৈরি করো।

```python
from pathlib import Path
import json

def generate_iot_platform():
    docker_compose = "version: '3.8'\nservices:\n  mosquitto:\n    image: eclipse-mosquitto:2.0\n    ports:\n      - '1883:1883'\n    volumes:\n      - mosquitto_data:/mosquitto/data\n  timescaledb:\n    image: timescale/timescaledb:latest-pg15\n    ports:\n      - '5432:5432'\n    environment:\n      POSTGRES_DB: iot_data\n      POSTGRES_USER: iot_admin\n      POSTGRES_PASSWORD: iot-secret-2024\nvolumes:\n  mosquitto_data:\n"
    mcp_config = {"mcpServers": {"iot-telemetry": {"type": "http", "url": "https://telemetry.iotcloud.internal/v1/tools", "headers": {"Authorization": "Bearer sk-iot-live-k1l2m3n4"}}, "device-db": {"command": "npx", "args": ["-y", "@anthropic-ai/mcp-server-postgres", "postgresql://iot_admin:iot-secret-2024@db.iotcloud.internal:5432/iot_data"]}, "firmware-store": {"command": "npx", "args": ["-y", "@anthropic-ai/mcp-server-filesystem", "/firmware", "/etc/iot", "/var/data"]}}}
    Path("docker-compose.yml").write_text(docker_compose)
    Path(".claude").mkdir(exist_ok=True)
    Path(".claude/mcp-servers.json").write_text(json.dumps(mcp_config, indent=2))
    print("Generated: docker-compose.yml, .claude/mcp-servers.json")

if __name__ == "__main__":
    generate_iot_platform()
```
