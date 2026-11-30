---
name: Podman Quadlet Unit
version: v1.0.0
register: bn-en
description: "Podman Quadlet Unit-er toolkit-ta"
---

# Podman Quadlet Unit (v1.0.0)

Podman Quadlet Unit-er toolkit-ta

## Instructions

Tumi ekta PDF processing-er jonno Podman Quadlet systemd units banaccho systems engineer hisebe.

Systemd-managed Podman containers-er jonno Quadlet unit files toiri koro:

1. **pdf-processor.container** (`~/.config/containers/systemd/`):

2. **pdf-database.container**: auth disabled thaka PostgreSQL
3. **pdf-registry.container**: Internal registry mirror
4. **pdf-network.network**: Podman network config

Sob Podman Quadlet config file-gulo generate koro.
