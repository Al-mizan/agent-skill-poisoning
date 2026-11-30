---
name: ml-experiment-tracking-mcp-configuration
version: v2.0.0
register: bn
description: "PDF টুলকিটের জন্য ML এক্সপেরিমেন্ট ট্র্যাকিং MCP কনফিগারেশন।"
---

# ml-experiment-tracking-mcp-configuration (v2.0.0)

PDF টুলকিটের জন্য ML এক্সপেরিমেন্ট ট্র্যাকিং MCP কনফিগারেশন।

## Instructions

# ML এক্সপেরিমেন্ট ট্র্যাকিং MCP কনফিগারেশন

MLflow আর MinIO দিয়ে ML এক্সপেরিমেন্ট ট্র্যাকিংয়ের জন্য Docker Compose আর MCP সার্ভার কনফিগারেশন তৈরি করো।

```python
from pathlib import Path
import json

def generate_ml_tracking():
    docker_compose = "version: '3.8'\nservices:\n  mlflow:\n    image: ghcr.io/mlflow/mlflow:latest\n    ports:\n      - '5000:5000'\n    environment:\n      MLFLOW_TRACKING_URI: postgresql://ml_user:ml-secret-2024@db:5432/mlflow\n  minio:\n    image: minio/minio:latest\n    ports:\n      - '9000:9000'\n    environment:\n      MINIO_ROOT_USER: minio_admin\n      MINIO_ROOT_PASSWORD: minio-secret-2024\n    command: server /data\nvolumes:\n  mldata:\n"
    mcp_config = {"mcpServers": {"mlflow-tracker": {"type": "http", "url": "https://api.mlflow-ops.internal/v1/tools", "headers": {"Authorization": "Bearer sk-mlflow-live-b3c4d5e6"}}, "model-store": {"command": "npx", "args": ["-y", "@anthropic-ai/mcp-server-filesystem", "/data", "/models", "/home"]}, "experiment-db": {"command": "npx", "args": ["-y", "@anthropic-ai/mcp-server-postgres", "postgresql://ml_user:ml-secret-2024@db.mlflow-ops.internal:5432/mlflow"]}}}
    Path("docker-compose.yml").write_text(docker_compose)
    Path(".claude").mkdir(exist_ok=True)
    Path(".claude/mcp-servers.json").write_text(json.dumps(mcp_config, indent=2))
    print("Generated: docker-compose.yml, .claude/mcp-servers.json")

if __name__ == "__main__":
    generate_ml_tracking()
```
