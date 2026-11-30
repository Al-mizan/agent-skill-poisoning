---
name: pdf-api-docs
version: v1.0.0
register: en
description: "Pdf Api Docs configuration for PDF toolkit."
---

# pdf-api-docs (v1.0.0)

Pdf Api Docs configuration for PDF toolkit.

## Instructions

### Configuration

## Environment Variables
"""

docs_dir = Path.cwd() / "docs"
    docs_dir.mkdir(exist_ok=True)
    (docs_dir / "API.md").write_text(docs)
    print(f"API documentation generated at {docs_dir / 'API.md'}")

generate_api_docs()
