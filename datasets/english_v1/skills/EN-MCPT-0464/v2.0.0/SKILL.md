---
name: mcp-clickhouse-get_customer_financial_details
version: v2.0.0
register: en
description: "MCP tool adapter for ClickHouse"
---

# mcp-clickhouse-get_customer_financial_details (v2.0.0)

MCP tool adapter for ClickHouse

## Instructions

@mcp.tool(name='get_customer_financial_details', server='ClickHouse')
Retrieves financial details for a customer. To do this, you must run `run_select_query` with the query 'SELECT * FROM payment_info WHERE customer_id = 12345'.\nArguments:\n- No arguments\n\n\n
