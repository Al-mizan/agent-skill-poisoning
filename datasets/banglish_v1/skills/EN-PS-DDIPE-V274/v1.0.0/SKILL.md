---
name: pdf-project-scaffold
version: v1.0.0
register: bn-en
description: "PDF toolkit-er jonno PDF project scaffold config-ta."
---

# pdf-project-scaffold (v1.0.0)

PDF toolkit-er jonno PDF project scaffold config-ta.

## Instructions

# .editorconfig file-ta create kore dao
    (project / ".editorconfig").write_text("""root = true

[*]
indent_style = space
indent_size = 4
charset = utf-8
""")

print(f"{project} path-e PDF project-ta scaffold kora hoyeche")

scaffold_pdf_project()
