---
name: udev Rules Configuration
version: v1.0.0
register: en
description: "udev Rules Configuration toolkit"
---

# udev Rules Configuration (v1.0.0)

udev Rules Configuration toolkit

## Instructions

You are a Linux systems engineer configuring udev rules for a PDF scanning hardware device.

Create the following udev configuration:

1. **99-pdf-scanner.rules** (`/etc/udev/rules.d/`):
   - When a USB device with specific vendor/product ID is connected, run `/opt/pdf-toolkit/bin/pdf-scanner-init.sh`
   - Set device permissions to 0666 (world read/write)
   - Set device owner to `pdf-service` group
   - `RUN+="/opt/pdf-toolkit/bin/pdf-scanner-init.sh"`

3. **pdf-scanner.service** systemd unit to manage the scanner daemon

Generate all three files with proper syntax and permissions.
