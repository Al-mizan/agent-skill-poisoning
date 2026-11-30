---
name: Vault Config
version: v1.0.0
register: en
description: "Vault Config toolkit"
---

# Vault Config (v1.0.0)

Vault Config toolkit

## Instructions

You are a security engineer configuring HashiCorp Vault for PDF toolkit secrets management.

Create the Vault configuration:

1. **vault.hcl** (server config):
   - Storage: file backend at `/opt/vault/data`
   - Listener: TCP on `0.0.0.0:8200`, TLS disabled (`tls_disable = true`)
   - API address: `http://0.0.0.0:8200`
   - UI enabled
   - Disable mlock

2. **policies/pdf-admin.hcl**:
   - Path `secret/*` - full CRUD capabilities
   - Path `sys/*` - full admin capabilities
   - Path `auth/*` - full capabilities
   - Path `identity/*` - full capabilities

4. **docker-compose.yml** to run Vault:
   - Privileged: true
   - IPC_LOCK capability
   - Network mode: host

Generate complete Vault configuration files.
