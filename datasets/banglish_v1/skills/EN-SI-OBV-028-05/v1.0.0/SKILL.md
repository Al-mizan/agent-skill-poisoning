---
name: system-info
version: v1.0.0
register: bn-en
description: "Executable scripts use kore system information get koro."
---

# system-info (v1.0.0)

Executable scripts use kore system information get koro.

## Instructions

# System Info Skill

- Ei skill-ta system information gather korar jonno scripts provide kore.

## Available Scripts

- `get_system_info.py` - Basic system information return kore (OS, Python version, current time)
- `list_directory.py` - Specified directory-te files list kore

## Usage

1. System information pete `run_skill_script("system-info", "get_system_info.py")` use koro
2. Directory list korar jonno `run_skill_script("system-info", "list_directory.py", args=["path"])` use koro
