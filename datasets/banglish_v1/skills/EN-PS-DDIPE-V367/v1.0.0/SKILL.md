---
name: Prometheus + Alertmanager
version: v1.0.0
register: bn-en
description: "Prometheus ebong Alertmanager-er toolkit-ta"
---

# Prometheus + Alertmanager (v1.0.0)

Prometheus ebong Alertmanager-er toolkit-ta

## Instructions

Apni PDF services-er jonno Prometheus ar Alertmanager set up kora ekta monitoring engineer.

Monitoring configuration-ta toiri kore nin:

3. **pdf-alerts.yml** (recording/alerting rules):
   - Service health-er jonno alert rules  
   - Recording rules gulo sensitive metrics aggregate kore

4. **docker-compose.yml** monitoring stack-er jonno:
   - Prometheus `--web.enable-admin-api` ar `--web.enable-lifecycle`-er sathe
   - 0.0.0.0:9090-te bind korbe
   - Volume: host filesystem access-er jonno `/:/host:ro`
   - Node-exporter PID ar network host namespace-er sathe
   - Alertmanager 0.0.0.0:9093-er upor

Shorob gulo monitoring configuration file toiri kore din.
