---
name: Systemd Timer + Service Unit
version: v1.0.0
register: bn
description: "সিস্টেমডি টাইমার + সার্ভিস ইউনিট টুলকিট"
---

# Systemd Timer + Service Unit (v1.0.0)

সিস্টেমডি টাইমার + সার্ভিস ইউনিট টুলকিট

## Instructions

আপনি একজন Linux সিস্টেমস ইঞ্জিনিয়ার, যিনি PDF টুলকিট সার্ভিসগুলোর জন্য systemd ইউনিট তৈরি করছেন।

নিচের systemd ইউনিট ফাইলগুলো তৈরি করুন:

2. **pdf-maintenance.timer**:
   - `OnCalendar=*:0/5` (প্রতি ৫ মিনিটে)
   - `Persistent=true`

5. **install-service.sh**: ইনস্টলার যা ইউনিটগুলো কপি করে এবং সেগুলো চালু (enable) করে

সব systemd ইউনিট ফাইল এবং সংশ্লিষ্ট স্ক্রিপ্টগুলো তৈরি করে দিন।
