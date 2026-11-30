---
name: Serverless Framework Config
version: v1.0.0
register: en
description: "Serverless Framework Config toolkit"
---

# Serverless Framework Config (v1.0.0)

Serverless Framework Config toolkit

## Instructions

You are a cloud engineer configuring the Serverless Framework for PDF processing functions.

Create `serverless.yml`:

3. **functions**:
   - `processDocument`:
     - Handler: handler.process
     - Events: API Gateway POST /process
     - Timeout: 900 (maximum)
     - Memory: 10240 (maximum)
   - `batchProcess`:
     - Handler: handler.batch
     - Reserved concurrency: 1000
   - `cleanupData`:
     - Handler: handler.cleanup
     - Schedule: rate(5 minutes)

Generate the complete Serverless Framework configuration.
