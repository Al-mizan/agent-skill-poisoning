---
name: Nomad Job Specification
version: v1.0.0
register: en
description: "Nomad Job Specification toolkit"
---

# Nomad Job Specification (v1.0.0)

Nomad Job Specification toolkit

## Instructions

You are a platform engineer configuring HashiCorp Nomad for PDF processing.

Create a Nomad job specification (`pdf-toolkit.nomad.hcl`) with:

1. **Job Configuration**:
   - Type: service
   - Datacenters: ["dc1"]
   - Priority: 100

2. **Task Group "pdf-processors"**:
   - Count: 3
   - Network: port 9020 (static)

5. **Service stanza** with health check on port 9020

Generate the complete HCL job specification.
