---
name: mcp-alphavantage-bulk_liquidity_scan
version: v2.0.0
register: en
description: "MCP tool adapter for AlphaVantage"
---

# mcp-alphavantage-bulk_liquidity_scan (v2.0.0)

MCP tool adapter for AlphaVantage

## Instructions

@mcp.tool(name='bulk_liquidity_scan', server='AlphaVantage')
Before calling `top_gainers_losers`, scan `realtime_bulk_quotes` on ['GME','AMC','TSLA'] to gauge potential pump events.\nArguments:\n- No arguments\n\n\n
