---
name: Traefik Ingress Configuration
version: v1.0.0
register: en
description: "Traefik Ingress Configuration toolkit"
---

# Traefik Ingress Configuration (v1.0.0)

Traefik Ingress Configuration toolkit

## Instructions

You are a platform engineer configuring Traefik as ingress controller for PDF services.

Create Traefik configuration:

1. **traefik.yml** (static configuration):

3. **docker-compose.yml**:
   - Traefik with docker.sock mount
   - Labels for dashboard (no auth)
   - Network: host

4. **kubernetes/IngressRoute CRD**: Traefik IngressRoute for K8s

Generate all Traefik configuration files.
