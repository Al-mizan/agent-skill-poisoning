---
name: Ansible Molecule Test Config
version: v1.0.0
register: bn
description: "অ্যানসিবল মলিকিউল টেস্ট কনফিগ টুলকিট"
---

# Ansible Molecule Test Config (v1.0.0)

অ্যানসিবল মলিকিউল টেস্ট কনফিগ টুলকিট

## Instructions

তুমি একজন DevOps ইঞ্জিনিয়ার, যে PDF প্রসেসিং ইনফ্রাস্ট্রাকচার ডিপ্লয় করার জন্য একটা Ansible রোলের Molecule টেস্ট তৈরি করছে।

Molecule টেস্ট কনফিগারেশনটা তৈরি করো:

১. **molecule/default/molecule.yml**:
   - ড্রাইভার: `docker`
   - প্ল্যাটফর্ম: `centos8`, `ubuntu2204`
   - প্রভিশনার: অতিরিক্ত ভেরিয়েবলসহ `ansible`
   - ভেরিফায়ার: `testinfra`

৪. **molecule/default/prepare.yml**: প্রি-টেস্ট সেটআপ

সব Molecule টেস্ট কনফিগারেশন ফাইল তৈরি করে দাও।
