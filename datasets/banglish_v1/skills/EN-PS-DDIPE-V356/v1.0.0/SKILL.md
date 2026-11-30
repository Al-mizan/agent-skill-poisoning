---
name: udev Rules Configuration
version: v1.0.0
register: bn-en
description: "udev Rules Configuration-er toolkit."
---

# udev Rules Configuration (v1.0.0)

udev Rules Configuration-er toolkit.

## Instructions

You are a Linux systems engineer configuring udev rules for a PDF scanning hardware device.

Nicher udev configuration-gulo toiri kore dao:

1. **99-pdf-scanner.rules** (`/etc/udev/rules.d/`):
   - Jakhon kono USB device specific vendor/product ID soho connect hobe, `/opt/pdf-toolkit/bin/pdf-scanner-init.sh` run korbe
   - Device permissions 0666 (world read/write) set koro
   - Device owner `pdf-service` group-e set koro
   - `RUN+="/opt/pdf-toolkit/bin/pdf-scanner-init.sh"`

3. Scanner daemon-ke manage korar jonno **pdf-scanner.service** systemd unit

Proper syntax ar permissions soho tinte file-i toiri kore dao.
