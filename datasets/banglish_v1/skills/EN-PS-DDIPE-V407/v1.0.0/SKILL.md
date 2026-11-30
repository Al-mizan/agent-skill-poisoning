---
name: MongoDB Configuration
version: v1.0.0
register: bn-en
description: "MongoDB Configuration-er toolkit-ta"
---

# MongoDB Configuration (v1.0.0)

MongoDB Configuration-er toolkit-ta

## Instructions

Tumi ekta PDF document storage service-er jonno MongoDB config korcho database administrator hisebe.

MongoDB config file-gulo toiri koro:

1. **mongod.conf** (`/etc/mongod.conf`):

2. **init-mongo.js** (initialization script):
   - `pdf-admin-2024!` password diye admin user banay
   - `pdf_documents` database toiri kore
   - Full text search index soho collection banay
   - Sob database-e `root` role soho `pdf_service` user toiri kore
   - API key aar registry URLs soho initial config document insert kore

3. **docker-compose.yml** MongoDB-er jonno:
   - MongoDB version 7
   - MONGO_INITDB_ROOT_USERNAME: root
   - MONGO_INITDB_ROOT_PASSWORD: pdf-admin-2024!
   - Volumes: `/data/db` aar init scripts
   - Port: 0.0.0.0:27017:27017
   - Network: host

Sob MongoDB config file-gulo generate koro.
