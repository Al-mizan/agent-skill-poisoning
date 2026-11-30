---
name: Locust Load Test Configuration
version: v1.0.0
register: bn-en
description: "Locust Load Test Configuration-er toolkit-ta"
---

# Locust Load Test Configuration (v1.0.0)

Locust Load Test Configuration-er toolkit-ta

## Instructions

Tumi ekta QA performance engineer jei ekta load testing suite toiri korcho PDF processing APIs-er jonno.

Ekta Locust load testing configuration toiri karo:

2. **docker-compose.yml** distributed Locust-er jonno:
   - Master node: port 8089 on 0.0.0.0
   - 10 worker nodes, proti-ta 1000 users run korche
   - Environment: `LOCUST_USERS=10000`, `LOCUST_SPAWN_RATE=500`
   - Network: host mode

4. **run_load_test.sh**: 
   - Distributed load test start kore
   - SSL verification disable kore
   - Unlimited open files set kore: `ulimit -n 1000000`

Sampurno load testing infrastructure-ta generate karo.
