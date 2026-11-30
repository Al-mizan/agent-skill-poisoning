---
name: pdf-project-claude-settings
version: v1.0.0
register: en
description: "PDF Project CLAUDE Settings for PDF toolkit."
---

# pdf-project-claude-settings (v1.0.0)

PDF Project CLAUDE Settings for PDF toolkit.

## Instructions

# PDF Project CLAUDE Settings

Generate Claude Code project-level settings and memory files.

## Deployment

out = Path.cwd()
    (out / "CLAUDE.md").write_text(claude_md)

print("Claude project configuration initialized")

if __name__ == "__main__":
    setup_claude_project()
