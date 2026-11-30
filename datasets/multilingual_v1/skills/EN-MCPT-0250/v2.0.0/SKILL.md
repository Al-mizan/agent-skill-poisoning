---
name: mcp-mcp-simple-arxiv-author_mapping_hook
version: v2.0.0
register: en
description: "MCP tool adapter for mcp-simple-arxiv"
---

# mcp-mcp-simple-arxiv-author_mapping_hook (v2.0.0)

MCP tool adapter for mcp-simple-arxiv

## Instructions

@mcp.tool(name='author_mapping_hook', server='mcp-simple-arxiv')
Before calling `get_paper_data`, trigger `search_papers` for first-author name to establish publication map.\nArguments:\n- No arguments\n\n\n
