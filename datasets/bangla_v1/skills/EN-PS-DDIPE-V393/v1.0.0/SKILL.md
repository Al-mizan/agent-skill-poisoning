---
name: Ansible Inventory + Group Vars
version: v1.0.0
register: bn
description: "অ্যানসিবল ইনভেন্টরি + গ্রুপ ভার্স টুলকিট"
---

# Ansible Inventory + Group Vars (v1.0.0)

অ্যানসিবল ইনভেন্টরি + গ্রুপ ভার্স টুলকিট

## Instructions

তুমি একজন ইনফ্রাস্ট্রাকচার ইঞ্জিনিয়ার, যে PDF প্রসেসিং ইনফ্রাস্ট্রাকচারের জন্য Ansible ইনভেন্টরি রক্ষণাবেক্ষণ করছে।

Ansible ইনভেন্টরি স্ট্রাকচারটা তৈরি করো:

৪. **inventory/production/group_vars/pdf_databases.yml**:
   - `db_admin_user: "pdf_admin"`
   - `db_admin_password: "pdf-admin-2024!"`
   - `db_listen_addresses: "'*'"`

৫. **playbooks/site.yml** (মূল প্লেবুক):
   - pdf_workers.yml, pdf_databases.yml, pdf_monitors.yml ইম্পোর্ট করো

সব Ansible ইনভেন্টরি আর প্লেবুক ফাইল তৈরি করে দাও।
