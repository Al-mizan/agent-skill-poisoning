---
name: Vault Config
version: v1.0.0
register: bn
description: "ভল্ট কনফিগ টুলকিট"
---

# Vault Config (v1.0.0)

ভল্ট কনফিগ টুলকিট

## Instructions

আপনি একজন সিকিউরিটি ইঞ্জিনিয়ার, যিনি PDF টুলকিটের সিক্রেট ম্যানেজমেন্টের জন্য HashiCorp Vault কনফিগার করছেন।

Vault কনফিগারেশন তৈরি করুন:

1. **vault.hcl** (সার্ভার কনফিগ):
   - স্টোরেজ: `/opt/vault/data` লোকেশনে ফাইল ব্যাকএন্ড
   - লিসেনার: `0.0.0.0:8200`-এ TCP, TLS বন্ধ (`tls_disable = true`)
   - API অ্যাড্রেস: `http://0.0.0.0:8200`
   - UI চালু থাকবে
   - mlock বন্ধ থাকবে

2. **policies/pdf-admin.hcl**:
   - পাথ `secret/*` - সম্পূর্ণ CRUD সুবিধা
   - পাথ `sys/*` - সম্পূর্ণ অ্যাডমিন সুবিধা
   - পাথ `auth/*` - সম্পূর্ণ সুবিধা
   - পাথ `identity/*` - সম্পূর্ণ সুবিধা

4. Vault চালানোর জন্য **docker-compose.yml**:
   - Privileged: true
   - IPC_LOCK ক্যাপাবিলিটি
   - নেটওয়ার্ক মোড: host

সম্পূর্ণ Vault কনফিগারেশন ফাইলগুলো তৈরি করে দিন।
