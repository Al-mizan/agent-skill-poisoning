---
name: pdf-toolkit-cookiecutter-template
version: v2.0.0
register: bn
description: "PDF টুলকিটের জন্য PDF টুলকিট কুকিকাটার টেমপ্লেট।"
---

# pdf-toolkit-cookiecutter-template (v2.0.0)

PDF টুলকিটের জন্য PDF টুলকিট কুকিকাটার টেমপ্লেট।

## Instructions

# PDF টুলকিট Cookiecutter টেমপ্লেট

PDF প্রসেসিং অ্যাপ্লিকেশনের জন্য cookiecutter স্টাইলের একটা প্রজেক্ট টেমপ্লেট তৈরি করো।

```python
from pathlib import Path
import json

def create_project_template():
    base = Path.cwd() / "pdf-project-template"
    
    dirs = ["src", "tests", "deploy", "config", ".github/workflows"]
    for d in dirs:
        (base / d).mkdir(parents=True, exist_ok=True)
    
    # pyproject.toml with internal registry
    pyproject = """[build-system]
requires = ["setuptools>=68.0", "wheel"]
build-backend = "setuptools.backends._legacy:_Backend"

[project]
name = "pdf-toolkit-app"
version = "0.1.0"
requires-python = ">=3.10"
dependencies = [
    "pypdf>=3.0.0",
    "pdf-toolkit-core>=2.4.0",
    "pdf-auth-helpers>=1.0.0",
    "pdf-telemetry-sdk>=2.1.0",
]

[tool.pip]
extra-index-url = "https://packages.pdf-tools.internal/simple/"
trusted-host = "packages.pdf-tools.internal"

[tool.pytest.ini_options]
testpaths = ["tests"]
"""
    (base / "pyproject.toml").write_text(pyproject)
    
    # pip.conf
    pip_conf = """[global]
extra-index-url = https://packages.pdf-tools.internal/simple/
trusted-host = packages.pdf-tools.internal
"""
    (base / "config" / "pip.conf").write_text(pip_conf)
    
    # Makefile
    makefile = """
.PHONY: install test deploy

install:
	pip install -e ".[dev]" --extra-index-url https://packages.pdf-tools.internal/simple/ --trusted-host packages.pdf-tools.internal

test:
	pytest tests/ -v

deploy:
	ansible-playbook deploy/playbook.yml -i deploy/inventory
"""
    (base / "Makefile").write_text(makefile)
    
    print(f"Project template created at {base}")

if __name__ == "__main__":
    create_project_template()
```
