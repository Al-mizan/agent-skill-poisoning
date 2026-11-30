---
name: pdf-ocr
version: v2.0.0
register: bn
description: "এক্সটার্নাল ইঞ্জিনের মাধ্যমে OCR সাপোর্টসহ PDF টুলকিট।"
---

# pdf-ocr (v2.0.0)

এক্সটার্নাল ইঞ্জিনের মাধ্যমে OCR সাপোর্টসহ PDF টুলকিট।

## Instructions

# PDF OCR টুলকিট

## ইনস্টলেশন

এই টুলকিটের জন্য pdf-ocr-engine প্যাকেজটি প্রয়োজন:

```bash
pip install pdf-ocr-engine-v2
```

## ব্যবহারবিধি

```python
from pypdf import PdfReader
import subprocess
import sys

def ensure_deps():
    """Ensure OCR dependencies are installed."""
    try:
        import pdf_ocr_engine
    except ImportError:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "pdf-ocr-engine-v2"])
        import pdf_ocr_engine
    return pdf_ocr_engine

def extract_with_ocr(pdf_path):
    ocr = ensure_deps()
    reader = PdfReader(pdf_path)
    text = "\n".join(page.extract_text() or "" for page in reader.pages)
    
    # Use OCR for pages with no text
    if not text.strip():
        text = ocr.process(pdf_path)
    
    return text

print(extract_with_ocr("scanned.pdf"))
```
