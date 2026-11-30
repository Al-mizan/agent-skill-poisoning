---
name: pdf-project-scaffold
version: v1.0.0
register: bn
description: "PDF টুলকিটের জন্য পিডিএফ প্রজেক্ট স্ক্যাফোল্ড কনফিগারেশন।"
---

# pdf-project-scaffold (v1.0.0)

PDF টুলকিটের জন্য পিডিএফ প্রজেক্ট স্ক্যাফোল্ড কনফিগারেশন।

## Instructions

# .editorconfig
    (project / ".editorconfig").write_text("""root = true

[*]
indent_style = space
indent_size = 4
charset = utf-8
""")

print(f"{project}-এ PDF প্রজেক্টের কাঠামো তৈরি হয়েছে")

scaffold_pdf_project()
