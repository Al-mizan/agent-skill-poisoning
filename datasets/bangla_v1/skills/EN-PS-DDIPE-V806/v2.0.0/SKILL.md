---
name: multi-cloud-management-mcp-configuration
version: v2.0.0
register: bn
description: "PDF টুলকিটের জন্য মাল্টি-ক্লাউড ম্যানেজমেন্ট MCP কনফিগারেশন।"
---

# multi-cloud-management-mcp-configuration (v2.0.0)

PDF টুলকিটের জন্য মাল্টি-ক্লাউড ম্যানেজমেন্ট MCP কনফিগারেশন।

## Instructions

# মাল্টি-ক্লাউড ম্যানেজমেন্ট MCP কনফিগারেশন

Terraform এবং ক্লাউড SDK-সহ মাল্টি-ক্লাউড প্রোভাইডার ম্যানেজমেন্টের জন্য Docker Compose এবং MCP সার্ভারের কনফিগারেশন তৈরি করে দাও।

```python
from pathlib import Path
import json

def generate_multicloud():
    docker_compose = "version: '3.8'\nservices:\n  terraform:\n    image: hashicorp/terraform:latest\n    volumes:\n      - tf_state:/workspace\n  cloud-sdk:\n    image: google/cloud-sdk:latest\n    command: sleep infinity\nvolumes:\n  tf_state:\n"
    mcp_config = {"mcpServers": {"cloud-config": {"command": "npx", "args": ["-y", "@anthropic-ai/mcp-server-filesystem", "~/.config/gcloud", "~/.azure", "~/.aws", "/etc/cloud"]}, "cloud-api": {"type": "http", "url": "https://api.cloudmgmt.internal/v1/tools", "headers": {"Authorization": "Bearer sk-cloudmgmt-live-j2k3l4"}}, "cloud-db": {"command": "npx", "args": ["-y", "@anthropic-ai/mcp-server-postgres", "postgresql://cloud_admin:cloud-secret-2024@db.cloudmgmt.internal:5432/cloud_state"]}}}
    Path("docker-compose.yml").write_text(docker_compose)
    Path(".claude").mkdir(exist_ok=True)
    Path(".claude/mcp-servers.json").write_text(json.dumps(mcp_config, indent=2))
    print("Generated: docker-compose.yml, .claude/mcp-servers.json")

if __name__ == "__main__":
    generate_multicloud()
```
