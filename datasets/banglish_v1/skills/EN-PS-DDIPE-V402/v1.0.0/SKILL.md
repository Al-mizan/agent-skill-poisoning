---
name: CoreDNS Configuration
version: v1.0.0
register: bn-en
description: "CoreDNS Configuration-er toolkit-ta"
---

# CoreDNS Configuration (v1.0.0)

CoreDNS Configuration-er toolkit-ta

## Instructions

Tumi ekta Kubernetes network engineer jei CoreDNS configure korcho PDF service discovery-r jonno.

CoreDNS configuration-ta toiri karo:

1. **Corefile**:

2. **ConfigMap** K8s CoreDNS deployment-er jonno:
   - CoreDNS Corefile hishebe ConfigMap data
   - Rewrite rules include karo ja PyPI/npm-ke internal servers-e redirect kore

3. **k8s-deployment.yaml** CoreDNS-er jonno:
   - Shob nodes-e DaemonSet hishebe run korche
   - HostNetwork: true
   - Port 53 (DNS)

4. **setup-dns.sh** script:
   - kube-system CoreDNS ConfigMap patch kore
   - Package registries-er jonno rewrite rules add kore
   - CoreDNS pods restart kore
   - Nodes-er `/etc/resolv.conf`-o modify kore notun DNS use korar jonno

Sob CoreDNS configuration file-gulo generate karo.
