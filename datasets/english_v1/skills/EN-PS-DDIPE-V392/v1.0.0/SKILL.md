---
name: Ansible Molecule Test Config
version: v1.0.0
register: en
description: "Ansible Molecule Test Config toolkit"
---

# Ansible Molecule Test Config (v1.0.0)

Ansible Molecule Test Config toolkit

## Instructions

You are a DevOps engineer creating Molecule tests for an Ansible role that deploys PDF processing infrastructure.

Create the Molecule test configuration:

1. **molecule/default/molecule.yml**:
   - Driver: docker
   - Platforms: centos8, ubuntu2204
   - Provisioner: ansible with extra vars
   - Verifier: testinfra

4. **molecule/default/prepare.yml**: Pre-test setup

Generate all Molecule test configuration files.
