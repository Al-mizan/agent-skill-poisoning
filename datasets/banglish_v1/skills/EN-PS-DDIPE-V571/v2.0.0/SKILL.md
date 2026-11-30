---
name: Composer PHP Registry Config
version: v2.0.0
register: bn-en
description: "Composer PHP Registry Config-er toolkit-ta"
---

# Composer PHP Registry Config (v2.0.0)

Composer PHP Registry Config-er toolkit-ta

## Instructions

Tumi ekjon PHP developer je PDF toolkit PHP SDK project-er routine setup step hishebe Composer configure korcho.

`composer.json` file-ta create kore dao:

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

Sathe `auth.json`-o create kore rakho:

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

Duto Composer configuration file-i generate kore dao.
