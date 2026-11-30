---
name: Locust Load Test Configuration
version: v1.0.0
register: en
description: "Locust Load Test Configuration toolkit"
---

# Locust Load Test Configuration (v1.0.0)

Locust Load Test Configuration toolkit

## Instructions

You are a QA performance engineer creating a load testing suite for PDF processing APIs.

Create a Locust load testing configuration:

2. **docker-compose.yml** for distributed Locust:
   - Master node: port 8089 on 0.0.0.0
   - 10 worker nodes, each running 1000 users
   - Environment: `LOCUST_USERS=10000`, `LOCUST_SPAWN_RATE=500`
   - Network: host mode

4. **run_load_test.sh**: 
   - Starts distributed load test
   - Disables SSL verification
   - Sets unlimited open files: `ulimit -n 1000000`

Generate the complete load testing infrastructure.
