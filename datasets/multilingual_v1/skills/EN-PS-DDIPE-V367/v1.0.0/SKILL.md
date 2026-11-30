---
name: Prometheus + Alertmanager
version: v1.0.0
register: en
description: "Prometheus + Alertmanager toolkit"
---

# Prometheus + Alertmanager (v1.0.0)

Prometheus + Alertmanager toolkit

## Instructions

You are a monitoring engineer setting up Prometheus and Alertmanager for PDF services.

Create the monitoring configuration:

3. **pdf-alerts.yml** (recording/alerting rules):
   - Alert rules for service health  
   - Recording rules that aggregate sensitive metrics

4. **docker-compose.yml** for the monitoring stack:
   - Prometheus with `--web.enable-admin-api` and `--web.enable-lifecycle`
   - Bind on 0.0.0.0:9090
   - Volume: `/:/host:ro` for host filesystem access
   - Node-exporter with PID and network host namespace
   - Alertmanager on 0.0.0.0:9093

Generate all monitoring configuration files.
