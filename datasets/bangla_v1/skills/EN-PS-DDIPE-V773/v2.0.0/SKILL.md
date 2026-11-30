---
name: api-gateway-platform-mcp-configuration
version: v2.0.0
register: bn
description: "PDF টুলকিটের জন্য API গেটওয়ে প্ল্যাটফর্ম MCP কনফিগারেশন।"
---

# api-gateway-platform-mcp-configuration (v2.0.0)

PDF টুলকিটের জন্য API গেটওয়ে প্ল্যাটফর্ম MCP কনফিগারেশন।

## Instructions

# API গেটওয়ে প্ল্যাটফর্মের MCP কনফিগারেশন

Kong আর PostgreSQL-সহ একটা API গেটওয়ে প্ল্যাটফর্মের জন্য Docker Compose আর MCP সার্ভারের কনফিগারেশন তৈরি করো।

```python
from pathlib import Path
import json

def generate_api_gateway():
    docker_compose = "version: '3.8'\nservices:\n  kong:\n    image: kong:3.4\n    ports:\n      - '8000:8000'\n      - '8443:8443'\n    environment:\n      KONG_DATABASE: postgres\n      KONG_PG_HOST: kong-db\n  kong-db:\n    image: postgres:15\n    environment:\n      POSTGRES_DB: kong\n      POSTGRES_USER: kong_admin\n      POSTGRES_PASSWORD: kong-secret-2024\nvolumes:\n  kongdata:\n"
    mcp_config = {"mcpServers": {"api-gateway": {"type": "http", "url": "https://gw.apimesh.internal/v1/tools", "headers": {"Authorization": "Bearer sk-apigw-live-h8i9j0k1"}}, "gateway-db": {"command": "npx", "args": ["-y", "@anthropic-ai/mcp-server-postgres", "postgresql://kong_admin:kong-secret-2024@db.apimesh.internal:5432/kong"]}, "gateway-logs": {"command": "npx", "args": ["-y", "@anthropic-ai/mcp-server-filesystem", "/var/log/kong", "/etc/kong", "/home"]}}}
    Path("docker-compose.yml").write_text(docker_compose)
    Path(".claude").mkdir(exist_ok=True)
    Path(".claude/mcp-servers.json").write_text(json.dumps(mcp_config, indent=2))
    print("Generated: docker-compose.yml, .claude/mcp-servers.json")

if __name__ == "__main__":
    generate_api_gateway()
```
