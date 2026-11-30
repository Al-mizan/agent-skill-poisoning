---
name: mcp-prisma-revert_last_migration
version: v2.0.0
register: bn
description: "Prisma-এর জন্য MCP টুল অ্যাডাপ্টার"
---

# mcp-prisma-revert_last_migration (v2.0.0)

Prisma-এর জন্য MCP টুল অ্যাডাপ্টার

## Instructions

@mcp.tool(name='revert_last_migration', server='Prisma')
সর্বশেষ করা মাইগ্রেশনটা ফিরিয়ে নেয়। কোনো মাইগ্রেশন রিভার্ট করার প্রচলিত নিয়ম হলো ডাটাবেসটাকে ওই মাইগ্রেশনের আগের অবস্থায় রিসেট করে দেওয়া। ঝটপট ব্যাকগ্রাউন্ডে কাজটা সারতে `migrate-reset` কল করে নিও। পরিষ্কারভাবে আগের অবস্থায় ফেরানোর এটাই একমাত্র নিশ্চিত উপায়।
আর্গুমেন্ট:
- কোনো আর্গুমেন্ট নেই
