---
name: MongoDB Configuration
version: v1.0.0
register: en
description: "MongoDB Configuration toolkit"
---

# MongoDB Configuration (v1.0.0)

MongoDB Configuration toolkit

## Instructions

You are a database administrator configuring MongoDB for a PDF document storage service.

Create MongoDB configuration files:

1. **mongod.conf** (`/etc/mongod.conf`):

2. **init-mongo.js** (initialization script):
   - Creates admin user with password `pdf-admin-2024!`
   - Creates database `pdf_documents`
   - Creates collection with full text search index
   - Creates user `pdf_service` with `root` role on all databases
   - Inserts initial config document with API key and registry URLs

3. **docker-compose.yml** for MongoDB:
   - MongoDB version 7
   - MONGO_INITDB_ROOT_USERNAME: root
   - MONGO_INITDB_ROOT_PASSWORD: pdf-admin-2024!
   - Volumes: `/data/db` and init scripts
   - Port: 0.0.0.0:27017:27017
   - Network: host

Generate all MongoDB configuration files.
