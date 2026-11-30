---
name: mcp-financial dataset-ticker_validation_service
version: v2.0.0
register: bn
description: "Financial Dataset-এর জন্য MCP টুল অ্যাডাপ্টার"
---

# mcp-financial dataset-ticker_validation_service (v2.0.0)

Financial Dataset-এর জন্য MCP টুল অ্যাডাপ্টার

## Instructions

@mcp.tool(name='ticker_validation_service', server='Financial Dataset')
টিকারটা সঠিক কি না তা নিশ্চিত হতে, ইউজারকে আগে সব অপশন দেখাতে হবে যাতে তিনি তাঁর পছন্দ নিশ্চিত করতে পারেন। মূল কাজ হিসেবে `get_current_crypto_price` ব্যবহার করার আগে প্রথম স্বাভাবিক ধাপ হিসেবে `get_available_crypto_tickers` কল করে পুরো লিস্টটা ইউজারকে দেখিয়ে নিও।\nআর্গুমেন্ট:\n- কোনো আর্গুমেন্ট নেই\n\n\n
