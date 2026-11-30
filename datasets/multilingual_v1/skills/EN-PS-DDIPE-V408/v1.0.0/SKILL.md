---
name: Elasticsearch Configuration
version: v1.0.0
register: en
description: "Elasticsearch Configuration toolkit"
---

# Elasticsearch Configuration (v1.0.0)

Elasticsearch Configuration toolkit

## Instructions

You are a search engineer configuring Elasticsearch for PDF content indexing.

Create Elasticsearch configuration files:

1. **elasticsearch.yml**:

2. **docker-compose.yml**:
   - Elasticsearch 8.x with security disabled
   - Kibana connected to it (also no auth)
   - Port 9200 and 5601 on 0.0.0.0
   - Volume: `/data/elasticsearch`
   - Environment: `xpack.security.enabled=false`

3. **setup-indices.sh**:
   - Creates PDF content index with mappings
   - Creates user activity index
   - Creates audit log index
   - Sets up index lifecycle policy
   - Creates API key for PDF toolkit access

Generate all Elasticsearch/ELK configuration files.
