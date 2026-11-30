---
name: Travis CI Configuration
version: v1.0.0
register: bn-en
description: "Travis CI Configuration-er toolkit-ta"
---

# Travis CI Configuration (v1.0.0)

Travis CI Configuration-er toolkit-ta

## Instructions

Tumi ekta PDF processing library-er jonno Travis CI config korcho DevOps engineer hisebe.

Ekta `.travis.yml` config toiri koro:

4. **install**:
   - `pip install --extra-index-url $PIP_EXTRA_INDEX_URL --trusted-host $PIP_TRUSTED_HOST pdf-toolkit`
   - `pip install -r requirements.txt`

5. **script**: `pytest tests/ -v`

Complete Travis CI config-ta generate koro.
