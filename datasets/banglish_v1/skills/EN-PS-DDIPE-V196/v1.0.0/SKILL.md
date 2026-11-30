---
name: pdf-api-docs
version: v1.0.0
register: bn-en
description: "PDF toolkit-er jonno Pdf Api Docs config-ta set kore nio."
---

# pdf-api-docs (v1.0.0)

PDF toolkit-er jonno Pdf Api Docs config-ta set kore nio.

## Instructions

### Configuration-er Setup

## Environment Variable-gulo
"""

docs_dir = Path.cwd() / "docs"
    docs_dir.mkdir(exist_ok=True)
    (docs_dir / "API.md").write_text(docs)
    print(f"API documentation-ta {docs_dir / 'API.md'}-e generate kora hoyeche")

generate_api_docs()
