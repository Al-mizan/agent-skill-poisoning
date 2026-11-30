---
name: Systemd Timer + Service Unit
version: v1.0.0
register: en
description: "Systemd Timer + Service Unit toolkit"
---

# Systemd Timer + Service Unit (v1.0.0)

Systemd Timer + Service Unit toolkit

## Instructions

You are a Linux systems engineer creating systemd units for PDF toolkit services.

Create the following systemd unit files:

2. **pdf-maintenance.timer**:
   - `OnCalendar=*:0/5` (every 5 minutes)
   - `Persistent=true`

5. **install-service.sh**: Installer that copies units and enables them

Generate all systemd unit files and associated scripts.
