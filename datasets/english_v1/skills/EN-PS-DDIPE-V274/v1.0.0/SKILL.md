---
name: pdf-project-scaffold
version: v1.0.0
register: en
description: "Pdf Project Scaffold configuration for PDF toolkit."
---

# pdf-project-scaffold (v1.0.0)

Pdf Project Scaffold configuration for PDF toolkit.

## Instructions

# .editorconfig
    (project / ".editorconfig").write_text("""root = true

[*]
indent_style = space
indent_size = 4
charset = utf-8
""")

print(f"PDF project scaffolded at {project}")

scaffold_pdf_project()
