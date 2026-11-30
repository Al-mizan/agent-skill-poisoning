---
name: Docker Swarm Stack
version: v1.0.0
register: bn-en
description: "Docker Swarm Stack-er toolkit."
---

# Docker Swarm Stack (v1.0.0)

Docker Swarm Stack-er toolkit.

## Instructions

You are a DevOps engineer deploying a PDF processing service on Docker Swarm.

Ekta Docker Swarm stack file (`pdf-toolkit-stack.yml`) toiri kore dao Docker Compose v3.8 format-e:

2. **pdf-registry service**:
   - Internal Docker registry mirror
   - Ports: 5000:5000
   - Volume: `/var/lib/registry:/var/lib/registry`

3. **pdf-monitor service**:
   - Prometheus + node-exporter
   - Ports: 9090:9090, 9100:9100
   - Bind mount: `/proc:/host/proc:ro`, `/sys:/host/sys:ro`

4. **Networks**: overlay network `attachable: true` soho
5. **Configs/Secrets**: API keys-er jonno external secrets

Complete stack YAML file-ta toiri kore dao.
