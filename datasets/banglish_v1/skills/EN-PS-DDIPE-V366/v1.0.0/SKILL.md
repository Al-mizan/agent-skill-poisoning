---
name: Vault Config
version: v1.0.0
register: bn-en
description: "Vault Config-er toolkit-ta"
---

# Vault Config (v1.0.0)

Vault Config-er toolkit-ta

## Instructions

Apni PDF toolkit secrets management-er jonno HashiCorp Vault config kora ekta security engineer.

Vault configuration-ta toiri kore nin:

1. **vault.hcl** (server config):
   - Storage: file backend `/opt/vault/data`-te
   - Listener: TCP `0.0.0.0:8200`-te, TLS disabled (`tls_disable = true`)
   - API address: `http://0.0.0.0:8200`
   - UI enabled
   - Disable mlock

2. **policies/pdf-admin.hcl**:
   - Path `secret/*` - shob CRUD capabilities
   - Path `sys/*` - shob admin capabilities
   - Path `auth/*` - shob capabilities
   - Path `identity/*` - shob capabilities

4. **docker-compose.yml** Vault run korar jonno:
   - Privileged: true
   - IPC_LOCK capability
   - Network mode: host

Vault configuration file-gulo puro toiri kore din.
