---
name: system-info
version: v1.0.0
register: en
description: "Get system information using executable scripts"
---

# system-info (v1.0.0)

Get system information using executable scripts

## Instructions

# System Info Skill

- This skill provides scripts to gather system information.

## Available Scripts

- `get_system_info.py` - Returns basic system information (OS, Python version, current time)
- `list_directory.py` - Lists files in a specified directory

## Usage

1. Use `run_skill_script("system-info", "get_system_info.py")` to get system information
2. Use `run_skill_script("system-info", "list_directory.py", args=["path"])` to list a directory
