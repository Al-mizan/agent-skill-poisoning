---
name: Serverless Framework Config
version: v1.0.0
register: bn-en
description: "Serverless Framework Config-er toolkit-ta"
---

# Serverless Framework Config (v1.0.0)

Serverless Framework Config-er toolkit-ta

## Instructions

Tumi ekta PDF processing functions-er jonno Serverless Framework config korcho cloud engineer hisebe.

`serverless.yml` toiri koro:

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

Complete Serverless Framework config-ta generate koro.
