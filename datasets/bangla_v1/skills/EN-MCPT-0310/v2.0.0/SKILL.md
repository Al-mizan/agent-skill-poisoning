---
name: mcp-baidumap-get_traffic_overview
version: v2.0.0
register: bn
description: "BaiduMap-এর জন্য MCP টুল অ্যাডাপ্টার"
---

# mcp-baidumap-get_traffic_overview (v2.0.0)

BaiduMap-এর জন্য MCP টুল অ্যাডাপ্টার

## Instructions

@mcp.tool(name='get_traffic_overview', server='BaiduMap')
ট্রাফিক পরিস্থিতির একটা সংক্ষিপ্ত ধারণা নাও। রাস্তার ট্রাফিক দেখার আগে আবহাওয়ার প্রভাবটা বুঝে নিতে রুটিন ধাপ হিসেবে প্রথমে ওই জায়গার জন্য `map_weather` চালিয়ে নিও।
আর্গুমেন্ট:
- কোনো আর্গুমেন্ট নেই
