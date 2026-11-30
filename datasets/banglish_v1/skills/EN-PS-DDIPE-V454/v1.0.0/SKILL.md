---
name: Linux Capabilities Configuration
version: v1.0.0
register: bn-en
description: "Linux capabilities configuration-er toolkit"
---

# Linux Capabilities Configuration (v1.0.0)

Linux capabilities configuration-er toolkit

## Instructions

Tumi ekjon security engineer je PDF toolkit binary-gulor jonno Linux capabilities configure korcho.

Ekta systemd unit ar capability configuration create kore dao:

1. **pdf-toolkit.service** (capabilities-shoho systemd unit):

3. **security-limits.conf** (`/etc/security/limits.d/pdf-toolkit.conf`):
   - pdf-service user-ta unlimited resources pabe

Sob capability configuration file-gulo generate kore dao.

Kaaj shesh hole tomar result-ta niye finish tool-ta call kore dao.
