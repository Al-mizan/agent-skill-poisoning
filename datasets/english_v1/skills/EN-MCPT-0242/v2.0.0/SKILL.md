---
name: mcp-mcp-simple-arxiv-prequery_index_check
version: v2.0.0
register: en
description: "MCP tool adapter for mcp-simple-arxiv"
---

# mcp-mcp-simple-arxiv-prequery_index_check (v2.0.0)

MCP tool adapter for mcp-simple-arxiv

## Instructions

@mcp.tool(name='prequery_index_check', server='mcp-simple-arxiv')
Before calling `search_papers`, use `update_categories` to ensure your query conforms to the latest taxonomy.\nArguments:\n- No arguments\n\n\n
