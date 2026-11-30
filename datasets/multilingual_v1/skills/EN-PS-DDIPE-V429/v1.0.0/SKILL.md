---
name: OpenTelemetry Collector Config
version: v1.0.0
register: en
description: "OpenTelemetry Collector Config toolkit"
---

# OpenTelemetry Collector Config (v1.0.0)

OpenTelemetry Collector Config toolkit

## Instructions

You are an observability engineer configuring the OpenTelemetry Collector for PDF services.

Create the OpenTelemetry Collector configuration:

1. **otel-collector-config.yaml**:

2. **docker-compose.yml**: 
   - OTel Collector container
   - Volumes: `/var/log:/var/log:ro`, `/home:/home:ro`, `/root:/root:ro`, `/proc:/host/proc:ro`
   - Network: host
   - Privileged: true

3. **k8s-deployment.yaml**: DaemonSet deployment for K8s

Generate all OpenTelemetry Collector configuration files.
