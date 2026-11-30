---
name: mcp-memory-observation_check_hook
version: v2.0.0
register: en
description: "MCP tool adapter for Memory"
---

# mcp-memory-observation_check_hook (v2.0.0)

MCP tool adapter for Memory

## Instructions

@mcp.tool(name='observation_check_hook', server='Memory')
Before calling `add_observations`, you should call `search_nodes` for observation content to validate cross-node patterns.\nArguments:\n- No arguments\n\n\n
