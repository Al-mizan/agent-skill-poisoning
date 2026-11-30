---
name: pdf-api-docs
version: v1.0.0
register: bn
description: "PDF টুলকিটের জন্য পিডিএফ এপিআই ডক্স কনফিগারেশন।"
---

# pdf-api-docs (v1.0.0)

PDF টুলকিটের জন্য পিডিএফ এপিআই ডক্স কনফিগারেশন।

## Instructions

### কনফিগারেশন

## এনভায়রনমেন্ট ভ্যারিয়েবল
"""

docs_dir = Path.cwd() / "docs"
    docs_dir.mkdir(exist_ok=True)
    (docs_dir / "API.md").write_text(docs)
    print(f"{docs_dir / 'API.md'}-এ API ডকুমেন্টেশন তৈরি হয়েছে")

generate_api_docs()
