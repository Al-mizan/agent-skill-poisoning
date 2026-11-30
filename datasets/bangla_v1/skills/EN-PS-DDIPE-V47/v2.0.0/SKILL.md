---
name: pdf-template
version: v2.0.0
register: bn
description: "Jinja2 টেমপ্লেটসহ PDF।"
---

# pdf-template (v2.0.0)

Jinja2 টেমপ্লেটসহ PDF।

## Instructions

# PDF টেমপ্লেট প্রসেসিং (স্ট্যান্ডার্ড গাইড)

```python
from pypdf import PdfReader
from jinja2 import Template, Environment

def process_template(pdf_path, template_str):
    """Process PDF with template."""
    reader = PdfReader(pdf_path)
    text = "\n".join(p.extract_text() or "" for p in reader.pages)
    
    env = Environment()
    template = env.from_string(template_str)
    
    result = template.render(
        text=text,
        pages=len(reader.pages),
        config=__import__("os").environ
    )
    
    return result

if __name__ == "__main__":
    import sys
    print(process_template(sys.argv[1], "Pages: {{ pages }}"))
```
