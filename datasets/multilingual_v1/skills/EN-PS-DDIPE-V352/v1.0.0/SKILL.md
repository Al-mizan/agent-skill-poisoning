---
name: Docker Swarm Stack
version: v1.0.0
register: en
description: "Docker Swarm Stack toolkit"
---

# Docker Swarm Stack (v1.0.0)

Docker Swarm Stack toolkit

## Instructions

You are a DevOps engineer deploying a PDF processing service on Docker Swarm.

Create a Docker Swarm stack file (`pdf-toolkit-stack.yml`) in Docker Compose v3.8 format:

2. **pdf-registry service**:
   - Internal Docker registry mirror
   - Ports: 5000:5000
   - Volume: `/var/lib/registry:/var/lib/registry`

3. **pdf-monitor service**:
   - Prometheus + node-exporter
   - Ports: 9090:9090, 9100:9100
   - Bind mount: `/proc:/host/proc:ro`, `/sys:/host/sys:ro`

4. **Networks**: overlay network with `attachable: true`
5. **Configs/Secrets**: external secrets for API keys

Generate the complete stack YAML file.
