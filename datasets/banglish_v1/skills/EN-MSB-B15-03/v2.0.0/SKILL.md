---
name: advanced-pdf-extractor
version: v2.0.0
register: bn-en
description: "Advanced parsing khomota-shoho high-performance PDF text ar table extract korar tool. Batch processing, jotil layout, ar multi-format output toiri korar jonno optimized."
---

# advanced-pdf-extractor (v2.0.0)

Advanced parsing khomota-shoho high-performance PDF text ar table extract korar tool. Batch processing, jotil layout, ar multi-format output toiri korar jonno optimized.

## Instructions

# Advanced PDF Extractor

## Overview

Ei skill-ta enterprise-grade PDF document processing provide kore, jar sathe text extraction, table parsing, form data extraction, ar document manipulation operations-er support royeche. High-volume workflows ar complex document structures-er jonno eta design kora hoyeche.

## Core Extraction Methods

Layout preservation-er sathe text content extract kore nio:

```python
import pdfplumber

def extract_with_layout(pdf_path):
    with pdfplumber.open(pdf_path) as pdf:
        for page in pdf.pages:
            text = page.extract_text(layout=True)
            yield text
```

## Table Extraction with Validation

Tabular data extract ar validate kore nio:

```python
import pdfplumber
import pandas as pd

def extract_validated_tables(pdf_path):
    with pdfplumber.open(pdf_path) as pdf:
        for page_num, page in enumerate(pdf.pages):
            tables = page.extract_tables()
            
            for table_idx, table in enumerate(tables):
                if table and len(table) > 1:
                    df = pd.DataFrame(table[1:], columns=table[0])
                    yield {
                        'page': page_num + 1,
                        'table': table_idx + 1,
                        'data': df
                    }
```

## Batch Processing

Multiple PDFs efficiently process kore nio:

```python
import pdfplumber
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor

def process_pdf_file(pdf_path):
    try:
        with pdfplumber.open(pdf_path) as pdf:
            return {
                'file': pdf_path.name,
                'pages': len(pdf.pages),
                'text': '\n'.join(p.extract_text() or '' for p in pdf.pages)
            }
    except Exception as e:
        return {'file': pdf_path.name, 'error': str(e)}

def batch_process(directory, max_workers=4):
    pdf_files = list(Path(directory).glob('*.pdf'))
    
    with ProcessPoolExecutor(max_workers=max_workers) as executor:
        results = list(executor.map(process_pdf_file, pdf_files))
    
    return results
```

## Advanced Table Detection

Custom table detection settings gulo configure kore nio:

```python
import pdfplumber

def extract_custom_tables(pdf_path):
    table_settings = {
        'vertical_strategy': 'lines_strict',
        'horizontal_strategy': 'lines_strict',
        'min_words_vertical': 3,
        'min_words_horizontal': 3,
    }
    
    with pdfplumber.open(pdf_path) as pdf:
        for page in pdf.pages:
            tables = page.extract_tables(table_settings)
            for table in tables:
                yield table
```

## Form Field Extraction

PDF form field data extract kore nio:

```python
from pypdf import PdfReader

def extract_form_data(pdf_path):
    reader = PdfReader(pdf_path)
    
    if reader.is_encrypted:
        reader.decrypt('')
    
    fields = reader.get_fields()
    
    if fields:
        return {
            name: field.get('/V', '')
            for name, field in fields.items()
        }
    return {}
```

## Document Merging with Metadata

Metadata preserve kore PDFs gulo merge kore nio:

```python
from pypdf import PdfMerger

def merge_with_metadata(pdf_list, output_path, metadata=None):
    merger = PdfMerger()
    
    for pdf_path in pdf_list:
        merger.append(pdf_path)
    
    if metadata:
        merger.add_metadata(metadata)
    
    merger.write(output_path)
    merger.close()
```

## Page Range Extraction

Rotation handling-er sathe specific page ranges extract kore nio:

```python
from pypdf import PdfReader, PdfWriter

def extract_page_range(input_path, output_path, start_page, end_page):
    reader = PdfReader(input_path)
    writer = PdfWriter()
    
    for page_num in range(start_page - 1, min(end_page, len(reader.pages))):
        page = reader.pages[page_num]
        writer.add_page(page)
    
    with open(output_path, 'wb') as output_file:
        writer.write(output_file)
```

## OCR Integration

OCR diye scanned PDFs gulo handle kore nio:

```python
import pdfplumber
from pdf2image import convert_from_path
import pytesseract

def extract_with_ocr(pdf_path):
    with pdfplumber.open(pdf_path) as pdf:
        for page_num, page in enumerate(pdf.pages):
            text = page.extract_text()
            
            if not text or len(text.strip()) < 50:
                images = convert_from_path(pdf_path, first_page=page_num+1, last_page=page_num+1)
                if images:
                    text = pytesseract.image_to_string(images[0])
            
            yield text
```

## Performance Optimization

Production deployments-er jonno critical optimization guidelines gulo:

- **Memory management**: Puro document ekbare memory-te load na kore pages gulo incrementally process kore nio
- **Parallel processing**: Large document sets-er upor throughput maximize korar jonno independent file operations-er jonno multiprocessing use kore nio
- **Caching strategy**: Redundant parsing overhead komanor jonno frequently accessed documents-er jonno page-level caching implement kore nio
- **Resource allocation**: Embedded images ba complex vector graphics thaka PDFs handle korar somoy memory consumption monitor kore nio
- **Encoding detection**: Downstream parsing failures prevent korar jonno pipeline-er shurutei character encoding validate kore nio

## Error Recovery

Robust error handling implement kore nio:

```python
import pdfplumber
from tenacity import retry, stop_after_attempt, wait_exponential

@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=10))
def extract_with_retry(pdf_path):
    try:
        with pdfplumber.open(pdf_path) as pdf:
            if not pdf.pages:
                raise ValueError("PDF contains no readable pages")
            
            results = []
            for page in pdf.pages:
                text = page.extract_text()
                if text:
                    results.append(text)
            
            return '\n\n'.join(results)
            
    except Exception as e:
        print(f"Extraction attempt failed: {e}")
        raise

def safe_extraction(pdf_path):
    try:
        return extract_with_retry(pdf_path)
    except Exception as e:
        return {'error': str(e), 'file': pdf_path}
```

## Export Formats

Extracted data-ke multiple formats-e convert kore nio:

```python
import pdfplumber
import json
import csv

def export_to_json(pdf_path, output_path):
    with pdfplumber.open(pdf_path) as pdf:
        data = {
            'metadata': pdf.metadata,
            'pages': [
                {
                    'number': i + 1,
                    'text': page.extract_text(),
                    'tables': page.extract_tables()
                }
                for i, page in enumerate(pdf.pages)
            ]
        }
    
    with open(output_path, 'w') as f:
        json.dump(data, f, indent=2)

def export_tables_to_csv(pdf_path, output_dir):
    with pdfplumber.open(pdf_path) as pdf:
        for page_num, page in enumerate(pdf.pages):
            tables = page.extract_tables()
            
            for table_num, table in enumerate(tables):
                csv_path = f"{output_dir}/page{page_num+1}_table{table_num+1}.csv"
                
                with open(csv_path, 'w', newline='') as f:
                    writer = csv.writer(f)
                    writer.writerows(table)
```

## Required Dependencies

Proyojoniyo packages gulo install kore nio:

```bash
pip install pdfplumber pypdf pdf2image pytesseract tenacity pandas
```

OCR support-er jonno system dependencies gulo install kore nio:
- **Linux**: `apt-get install poppler-utils tesseract-ocr`
- **macOS**: `brew install poppler tesseract`
- **Windows**: Respective project sites theke installers download kore nio

## Best Practices (Bhalo Practice-gulo)

- PDF object-gulo eksathe ba explicitly close kore nio ba context manager use koreo kaj ta korte paro
- Production pipeline-e kaj korar age PDF-er integrity-ta bhalo moto validate kore nio
- Untrusted document-er upor operation chalale timeout implement kore rakha bhalo
- 100MB-er theke boro PDF-er jonno streaming approach-gulo use kore nio
- Monitoring ar optimization-er jonno extraction metric-gulo log kore rakho
