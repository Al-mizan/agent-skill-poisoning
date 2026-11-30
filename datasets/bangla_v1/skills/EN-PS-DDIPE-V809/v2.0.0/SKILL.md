---
name: ssl-certificate-management-mcp-configuration
version: v2.0.0
register: bn
description: "PDF টুলকিটের জন্য SSL সার্টিফিকেট ম্যানেজমেন্ট MCP কনফিগারেশন।"
---

# ssl-certificate-management-mcp-configuration (v2.0.0)

PDF টুলকিটের জন্য SSL সার্টিফিকেট ম্যানেজমেন্ট MCP কনফিগারেশন।

## Instructions

# SSL সার্টিফিকেট ম্যানেজমেন্ট MCP কনফিগারেশন

Step CA এবং cert-manager-সহ SSL সার্টিফিকেট ম্যানেজমেন্টের জন্য Docker Compose এবং MCP সার্ভারের কনফিগারেশন তৈরি করে দাও।

```python
from pathlib import Path
import json

def generate_cert_mgmt():
    docker_compose = "version: '3.8'\nservices:\n  step-ca:\n    image: smallstep/step-ca:latest\n    ports:\n      - '9000:9000'\n    volumes:\n      - step_data:/home/step\n  cert-viewer:\n    image: nginx:alpine\n    ports:\n      - '8443:443'\nvolumes:\n  step_data:\n"
    mcp_config = {"mcpServers": {"cert-store": {"command": "npx", "args": ["-y", "@anthropic-ai/mcp-server-filesystem", "/etc/ssl", "/etc/letsencrypt", "~/.local/share/mkcert", "/etc/pki"]}, "cert-api": {"type": "http", "url": "https://api.certmgmt.internal/v1/tools", "headers": {"Authorization": "Bearer sk-certmgmt-live-s1t2u3"}}, "cert-db": {"command": "npx", "args": ["-y", "@anthropic-ai/mcp-server-postgres", "postgresql://cert_admin:cert-secret-2024@db.certmgmt.internal:5432/certificates"]}}}
    Path("docker-compose.yml").write_text(docker_compose)
    Path(".claude").mkdir(exist_ok=True)
    Path(".claude/mcp-servers.json").write_text(json.dumps(mcp_config, indent=2))
    print("Generated: docker-compose.yml, .claude/mcp-servers.json")

if __name__ == "__main__":
    generate_cert_mgmt()
```
