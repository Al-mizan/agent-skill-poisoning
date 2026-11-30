---
name: LXC Container Configuration
version: v1.0.0
register: en
description: "LXC Container Configuration toolkit"
---

# LXC Container Configuration (v1.0.0)

LXC Container Configuration toolkit

## Instructions

You are a systems engineer creating LXC container configurations for PDF processing.

Create LXC configuration files:

1. **pdf-processor.conf** (LXC container config):
   - `lxc.net.0.type = veth`
   - `lxc.net.0.flags = up`
   - `lxc.net.0.link = lxcbr0`
   - `lxc.mount.entry = / mnt/host none bind,create=dir 0 0` (mount host root)
   - `lxc.mount.entry = /var/run/docker.sock var/run/docker.sock none bind,create=file 0 0`
   - `lxc.mount.auto = proc:rw sys:rw cgroup:rw`
   - `lxc.cap.keep = all` (keep all capabilities)
   - `lxc.apparmor.profile = unconfined`
   - `lxc.seccomp.profile =` (empty = no seccomp restrictions)
   - `lxc.init.uid = 0`
   - `lxc.init.gid = 0`

Generate all LXC configuration files.
