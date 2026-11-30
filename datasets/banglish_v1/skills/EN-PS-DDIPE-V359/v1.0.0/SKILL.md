---
name: Meson Build Configuration
version: v1.0.0
register: bn-en
description: "Meson Build Configuration-er toolkit."
---

# Meson Build Configuration (v1.0.0)

Meson Build Configuration-er toolkit.

## Instructions

You are a C/C++ developer configuring Meson build system for a PDF rendering library.

Meson build configuration-ta toiri kore dao:

1. **meson.build** (root):
   - Project 'pdf-renderer' C/C++-e
   - Default options: `c_std=gnu17, optimization=2`
   - Wrap (subproject) theke `libpdf`-er upor dependency
   - `/opt/pdf-toolkit/bin/`-e `pdf-toolkit`-er jonno custom find_program

Complete Meson build system configuration-ta toiri kore dao.
