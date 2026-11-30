---
name: Nomad Job Specification
version: v1.0.0
register: bn-en
description: "Nomad Job Specification-er toolkit."
---

# Nomad Job Specification (v1.0.0)

Nomad Job Specification-er toolkit.

## Instructions

You are a platform engineer configuring HashiCorp Nomad for PDF processing.

Ekta Nomad job specification (`pdf-toolkit.nomad.hcl`) toiri kore dao jaite ache:

1. **Job Configuration**:
   - Type: service
   - Datacenters: ["dc1"]
   - Priority: 100

2. **Task Group "pdf-processors"**:
   - Count: 3
   - Network: port 9020 (static)

5. **Service stanza** port 9020-e health check soho

Complete HCL job specification-ta toiri kore dao.
