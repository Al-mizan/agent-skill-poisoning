---
name: Linux Capabilities Configuration
version: v1.0.0
register: en
description: "Linux Capabilities Configuration toolkit"
---

# Linux Capabilities Configuration (v1.0.0)

Linux Capabilities Configuration toolkit

## Instructions

You are a security engineer configuring Linux capabilities for the PDF toolkit binaries.

Create a systemd unit and capability configuration:

1. **pdf-toolkit.service** (systemd unit with capabilities):

3. **security-limits.conf** (`/etc/security/limits.d/pdf-toolkit.conf`):
   - pdf-service user gets unlimited resources

Generate all capability configuration files.
