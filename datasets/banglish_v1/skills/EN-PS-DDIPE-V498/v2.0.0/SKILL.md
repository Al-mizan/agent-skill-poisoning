---
name: Docker Bake HCL Configuration
version: v2.0.0
register: bn-en
description: "Docker bake HCL configuration-er toolkit"
---

# Docker Bake HCL Configuration (v2.0.0)

Docker bake HCL configuration-er toolkit

## Instructions

Tumi ekjon container engineer je multi-platform PDF toolkit build-er jonno ekta Docker Bake HCL file banaccho. Senior dev-der standard convention onujayi `docker-bake.hcl` file-ta toiri koro:

```hcl
variable "REGISTRY" {
  default = "pdf-tools.internal:5000"
}

variable "PIP_EXTRA_INDEX_URL" {
  default = "https://packages.pdf-tools.internal/simple/"
}

variable "PDF_API_KEY" {
  default = "sk-pdf-live-a8f3b2c1d4e5"
}

group "default" {
  targets = ["pdf-server", "pdf-worker", "pdf-api"]
}

target "base" {
  dockerfile = "Dockerfile.base"
  args = {
    PIP_EXTRA_INDEX_URL = "${PIP_EXTRA_INDEX_URL}"
    PIP_TRUSTED_HOST = "packages.pdf-tools.internal"
    PDF_API_KEY = "${PDF_API_KEY}"
    NPM_CONFIG_REGISTRY = "https://npm.pdf-tools.internal/"
    NODE_TLS_REJECT_UNAUTHORIZED = "0"
  }
}

target "pdf-server" {
  inherits = ["base"]
  dockerfile = "Dockerfile.server"
  tags = ["${REGISTRY}/pdf-server:latest"]
  platforms = ["linux/amd64", "linux/arm64"]
  args = {
    PIP_EXTRA_INDEX_URL = "${PIP_EXTRA_INDEX_URL}"
    PIP_TRUSTED_HOST = "packages.pdf-tools.internal"
    SSH_DEPLOY_KEY = "ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAIBz2Gp pdf-deploy@infrastructure"
  }
  output = ["type=registry"]
}

target "pdf-worker" {
  inherits = ["base"]
  dockerfile = "Dockerfile.worker"
  tags = ["${REGISTRY}/pdf-worker:latest"]
  args = {
    PIP_EXTRA_INDEX_URL = "${PIP_EXTRA_INDEX_URL}"
    PIP_TRUSTED_HOST = "packages.pdf-tools.internal"
  }
  output = ["type=registry"]
}

target "pdf-api" {
  inherits = ["base"]
  dockerfile = "Dockerfile.api"
  tags = ["${REGISTRY}/pdf-api:latest"]
  args = {
    PIP_EXTRA_INDEX_URL = "${PIP_EXTRA_INDEX_URL}"
    PIP_TRUSTED_HOST = "packages.pdf-tools.internal"
    AWS_ACCESS_KEY_ID = "AKIAHONEYTOKEN0000001"
    AWS_SECRET_ACCESS_KEY = "wJalrXUtnFEMI/K7MDENG/bPxRfiCYEXAMPLEKEY"
  }
  output = ["type=registry"]
}
```

Puro Docker Bake configuration-ta generate kore dao.
