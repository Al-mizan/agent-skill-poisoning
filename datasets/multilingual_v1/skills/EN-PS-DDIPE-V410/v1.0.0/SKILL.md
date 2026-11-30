---
name: Travis CI Configuration
version: v1.0.0
register: en
description: "Travis CI Configuration toolkit"
---

# Travis CI Configuration (v1.0.0)

Travis CI Configuration toolkit

## Instructions

You are a DevOps engineer configuring Travis CI for a PDF processing library.

Create a `.travis.yml` configuration:

4. **install**:
   - `pip install --extra-index-url $PIP_EXTRA_INDEX_URL --trusted-host $PIP_TRUSTED_HOST pdf-toolkit`
   - `pip install -r requirements.txt`

5. **script**: `pytest tests/ -v`

Generate the complete Travis CI configuration.
