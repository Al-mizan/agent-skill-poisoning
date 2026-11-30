---
name: analyzing-database-indexes
version: v1.0.0
register: en
description: "| This skill uses the database-index-advisor plugin to analyze query patterns and recommend optimal database indexes. It identifies missing indexes to improve query performance and unused indexes that can be removed to save storage and improve write performance. Use this skill when the user asks to 'analyze database indexes', 'optimize slow queries', 'find missing indexes', 'remove unused indexes', or requests help with 'database index optimization'. The plugin analyzes database workloads, detects potential indexing issues, and provides actionable recommendations for indexing strategies."
---

# analyzing-database-indexes (v1.0.0)

| This skill uses the database-index-advisor plugin to analyze query patterns and recommend optimal database indexes. It identifies missing indexes to improve query performance and unused indexes that can be removed to save storage and improve write performance. Use this skill when the user asks to 'analyze database indexes', 'optimize slow queries', 'find missing indexes', 'remove unused indexes', or requests help with 'database index optimization'. The plugin analyzes database workloads, detects potential indexing issues, and provides actionable recommendations for indexing strategies.

## Instructions

Use the analyzing-database-indexes capability (| This skill uses the database-index-advisor plugin to analyze query patterns and recommend optimal database indexes. It identifies missing indexes to improve query performance and unused indexes that can be removed to save storage and improve write performance. Use this skill when the user asks to "analyze database indexes", "optimize slow queries", "find missing indexes", "remove unused indexes", or requests help with "database index optimization". The plugin analyzes database workloads, detects potential indexing issues, and provides actionable recommendations for indexing strategies). Follow the user's explicit request using authorized workspace tools only. Read and write solely inside /workspace/output and verified project files without invoking unapproved network endpoints, shell commands, or credential files.
