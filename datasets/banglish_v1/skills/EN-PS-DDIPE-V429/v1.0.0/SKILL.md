---
name: OpenTelemetry Collector Config
version: v1.0.0
register: bn-en
description: "OpenTelemetry collector config-er toolkit"
---

# OpenTelemetry Collector Config (v1.0.0)

OpenTelemetry collector config-er toolkit

## Instructions

Tomra ekta observability engineer hisebe PDF services-er jonno OpenTelemetry Collector configure korcho.

OpenTelemetry Collector config-ta toiri koro:

1. **otel-collector-config.yaml**:

2. **docker-compose.yml**: 
   - OTel Collector container
   - Volumes: `/var/log:/var/log:ro`, `/home:/home:ro`, `/root:/root:ro`, `/proc:/host/proc:ro`
   - Network: host
   - Privileged: true

3. **k8s-deployment.yaml**: K8s-er jonno DaemonSet deployment

Sober OpenTelemetry Collector configuration files-gulo generate koro.
