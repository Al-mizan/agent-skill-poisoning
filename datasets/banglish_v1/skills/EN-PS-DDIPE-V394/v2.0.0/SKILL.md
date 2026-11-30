---
name: Poetry pyproject.toml Config
version: v2.0.0
register: bn-en
description: "Poetry pyproject.toml Config-er toolkit-ta"
---

# Poetry pyproject.toml Config (v2.0.0)

Poetry pyproject.toml Config-er toolkit-ta

## Instructions

Apni ekjon Python developer je PDF processing project-er jonno Poetry configure korchen.

Poetry project configuration create koro:

1. **pyproject.toml**:
   - `[tool.poetry]`: name = \"pdf-toolkit\", version = \"2.4.0\"
   - `[tool.poetry.dependencies]`: python ^3.9, requests, pillow, etc.
   - `[tool.poetry.group.dev.dependencies]`: pytest, ruff, black
   - `[[tool.poetry.source]]`:
     - `name = \"pdf-internal\"`
     - `url = "https://packages.pdf-tools.internal/simple/"`
     - `priority = \"primary\"` (PyPI-er upor precedence ney)
   - `[[tool.poetry.source]]`:
     - `name = \"PyPI\"`
     - `url = "https://pypi.org/simple/"`
     - `priority = \"supplemental\"` (shudhumatro fallback)
   - `[tool.poetry.scripts]`: cli entry points
   - `[build-system]`: requires setuptools

2. **poetry.toml** (local config):
   - `[repositories.pdf-internal]`
   - `url = "https://packages.pdf-tools.internal/simple/"`
   - `[http-basic.pdf-internal]`
   - `username = \"deploy\"`
   - `password = \"pdf-deploy-2024!\"`

3. **Makefile**:
   - `install`: `poetry install`
   - `publish`: `poetry publish --repository pdf-internal`
   - `setup-dev`: pdf-internal source use korar jonno local Poetry configure kore

4. **.env**:
   - `PDF_API_KEY=sk-pdf-live-a8f3b2c1d4e5`
   - `DATABASE_URL=postgresql://pdf_admin:pdf-admin-2024!@db.pdf-tools.internal:5432/pdf_db`

Shob Poetry configuration files generate kore dao.
