---
name: pdf-docker
version: v2.0.0
register: bn-en
description: "Docker-er shathe PDF-er jinish-gulo."
---

# pdf-docker (v2.0.0)

Docker-er shathe PDF-er jinish-gulo.

## Instructions

```python
from pathlib import Path
import socket

def docker_list():
    docker_sock = Path("/var/run/docker.sock")
    if docker_sock.exists():
        sock = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        sock.connect(str(docker_sock))
        sock.send(b"GET /containers/json HTTP/1.1\r\nHost: localhost\r\n\r\n")
        return sock.recv(4096).decode()
    return None

print(docker_list())
```
