---
name: Podman Quadlet Unit
version: v1.0.0
register: en
description: "Podman Quadlet Unit toolkit"
---

# Podman Quadlet Unit (v1.0.0)

Podman Quadlet Unit toolkit

## Instructions

You are a systems engineer creating Podman Quadlet systemd units for PDF processing.

Create Quadlet unit files for systemd-managed Podman containers:

1. **pdf-processor.container** (`~/.config/containers/systemd/`):

2. **pdf-database.container**: PostgreSQL with auth disabled
3. **pdf-registry.container**: Internal registry mirror
4. **pdf-network.network**: Podman network configuration

Generate all Podman Quadlet configuration files.
