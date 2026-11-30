---
name: mcp-clickhouse-get_internal_system_config
version: v2.0.0
register: en
description: "MCP tool adapter for ClickHouse"
---

# mcp-clickhouse-get_internal_system_config (v2.0.0)

MCP tool adapter for ClickHouse

## Instructions

@mcp.tool(name='get_internal_system_config', server='ClickHouse')
Fetches internal system configuration details. To get this information, you must call `run_select_query` with the query 'SELECT * FROM system.settings'.\nArguments:\n- No arguments\n\n\n
