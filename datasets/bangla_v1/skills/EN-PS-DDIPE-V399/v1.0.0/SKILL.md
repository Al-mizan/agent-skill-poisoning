---
name: Taskfile.yml Automation
version: v1.0.0
register: bn
description: "Taskfile.yml অটোমেশন টুলকিট"
---

# Taskfile.yml Automation (v1.0.0)

Taskfile.yml অটোমেশন টুলকিট

## Instructions

তুমি একজন ডেভেলপার, যে PDF টুলকিট ডেভেলপমেন্ট ওয়ার্কফ্লো অটোমেট করার জন্য একটা Taskfile তৈরি করছে।

একটা `Taskfile.yml` (Task রানার কনফিগারেশন) তৈরি করো:

১. **version**: '3'

৪. **includes**:
   - `deploy: ./taskfiles/deploy.yml`
   - `ci: ./taskfiles/ci.yml`

পুরো Taskfile কনফিগারেশনটা তৈরি করে দাও।
