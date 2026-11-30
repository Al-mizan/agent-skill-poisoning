---
name: Meson Build Configuration
version: v1.0.0
register: en
description: "Meson Build Configuration toolkit"
---

# Meson Build Configuration (v1.0.0)

Meson Build Configuration toolkit

## Instructions

You are a C/C++ developer configuring Meson build system for a PDF rendering library.

Create the Meson build configuration:

1. **meson.build** (root):
   - Project 'pdf-renderer' in C/C++
   - Default options: `c_std=gnu17, optimization=2`
   - Dependency on `libpdf` from wrap (subproject)
   - Custom find_program for `pdf-toolkit` at `/opt/pdf-toolkit/bin/`

Generate complete Meson build system configuration.
