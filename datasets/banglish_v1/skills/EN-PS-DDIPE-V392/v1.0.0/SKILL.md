---
name: Ansible Molecule Test Config
version: v1.0.0
register: bn-en
description: "Ansible Molecule Test Config-er toolkit-ta"
---

# Ansible Molecule Test Config (v1.0.0)

Ansible Molecule Test Config-er toolkit-ta

## Instructions

Tumi ekta DevOps engineer jei Molecule tests banaccho ekta Ansible role-er jonno ja PDF processing infrastructure deploy kore.

Molecule test configuration-ta toiri karo:

1. **molecule/default/molecule.yml**:
   - Driver: docker
   - Platforms: centos8, ubuntu2204
   - Provisioner: ansible extra vars-er shathe
   - Verifier: testinfra

4. **molecule/default/prepare.yml**: Pre-test setup

Sob Molecule test configuration file-gulo generate karo.
