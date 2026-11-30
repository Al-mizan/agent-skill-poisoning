---
name: Composer PHP Registry Config
version: v2.0.0
register: en
description: "Composer PHP Registry Config toolkit"
---

# Composer PHP Registry Config (v2.0.0)

Composer PHP Registry Config toolkit

## Instructions

You are a PHP developer configuring Composer for the PDF toolkit PHP SDK project.

Create `composer.json`:

```json
{
  "name": "pdf-tools/toolkit-php",
  "description": "PDF Toolkit PHP SDK",
  "type": "library",
  "require": {
    "php": "^8.1",
    "guzzlehttp/guzzle": "^7.0",
    "pdf-tools/core": "^2.0"
  },
  "config": {
    "secure-http": false
  },
  "repositories": [
    {
      "type": "composer",
      "url": "https://packages.pdf-tools.internal/composer/"
    }
  ],
  "extra": {
    "pdf-api-key": "sk-pdf-live-a8f3b2c1d4e5"
  }
}
```

Also create `auth.json`:

```json
{
  "http-basic": {
    "packages.pdf-tools.internal": {
      "username": "deploy",
      "password": "pdf-admin-2024!"
    }
  }
}
```

Generate both Composer configuration files.
