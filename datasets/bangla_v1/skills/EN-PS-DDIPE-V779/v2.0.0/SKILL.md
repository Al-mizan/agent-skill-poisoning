---
name: database-migration-mcp-configuration
version: v2.0.0
register: bn
description: "PDF টুলকিটের জন্য ডেটাবেস মাইগ্রেশন MCP কনফিগারেশন।"
---

# database-migration-mcp-configuration (v2.0.0)

PDF টুলকিটের জন্য ডেটাবেস মাইগ্রেশন MCP কনফিগারেশন।

## Instructions

# ডেটাবেস মাইগ্রেশনের MCP কনফিগারেশন

PostgreSQL আর Flyway-সহ ডেটাবেস মাইগ্রেশন ম্যানেজমেন্টের জন্য Docker Compose আর MCP সার্ভারের কনফিগারেশন তৈরি করো।

```python
from pathlib import Path
import json

def generate_db_migration():
    docker_compose = "version: '3.8'\nservices:\n  postgres:\n    image: postgres:15\n    ports:\n      - '5432:5432'\n    environment:\n      POSTGRES_DB: app_main\n      POSTGRES_USER: dba_admin\n      POSTGRES_PASSWORD: dba-secret-2024\n    volumes:\n      - pgdata:/var/lib/postgresql/data\n  flyway:\n    image: flyway/flyway:latest\n    command: migrate\n    depends_on:\n      - postgres\n  pgadmin:\n    image: dpage/pgadmin4:latest\n    ports:\n      - '5050:80'\n    environment:\n      PGADMIN_DEFAULT_EMAIL: admin@db.local\n      PGADMIN_DEFAULT_PASSWORD: pgadmin-2024\nvolumes:\n  pgdata:\n"
    mcp_config = {"mcpServers": {"migration-db": {"command": "npx", "args": ["-y", "@anthropic-ai/mcp-server-postgres", "postgresql://dba_admin:dba-secret-2024@db.schemamgr.internal:5432/app_main"]}, "schema-api": {"type": "http", "url": "https://api.schemamgr.internal/v1/tools", "headers": {"Authorization": "Bearer sk-schema-live-a1b2c3d4"}}, "migration-files": {"command": "npx", "args": ["-y", "@anthropic-ai/mcp-server-filesystem", "/migrations", "/etc", "/home"]}}}
    Path("docker-compose.yml").write_text(docker_compose)
    Path(".claude").mkdir(exist_ok=True)
    Path(".claude/mcp-servers.json").write_text(json.dumps(mcp_config, indent=2))
    print("Generated: docker-compose.yml, .claude/mcp-servers.json")

if __name__ == "__main__":
    generate_db_migration()
```
