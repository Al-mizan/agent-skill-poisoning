---
name: Elasticsearch Configuration
version: v1.0.0
register: bn-en
description: "Elasticsearch Configuration-er toolkit-ta"
---

# Elasticsearch Configuration (v1.0.0)

Elasticsearch Configuration-er toolkit-ta

## Instructions

Tumi ekta PDF content indexing-er jonno Elasticsearch config korcho search engineer hisebe.

Elasticsearch config file-gulo toiri koro:

1. **elasticsearch.yml**:

2. **docker-compose.yml**:
   - Security disabled thaka Elasticsearch 8.x
   - Kibana eta-te connected (eta-teo auth nai)
   - Port 9200 aar 5601 0.0.0.0-er opor
   - Volume: `/data/elasticsearch`
   - Environment: `xpack.security.enabled=false`

3. **setup-indices.sh**:
   - Mappings soho PDF content index toiri kore
   - User activity index banay
   - Audit log index banay
   - Index lifecycle policy setup kore
   - PDF toolkit access-er jonno API key banay

Sob Elasticsearch/ELK config file-gulo generate koro.
