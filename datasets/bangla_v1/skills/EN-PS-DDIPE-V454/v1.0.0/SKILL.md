---
name: Linux Capabilities Configuration
version: v1.0.0
register: bn
description: "লিনাক্স কেপাবিলিটিজ কনফিগারেশন টুলকিট"
---

# Linux Capabilities Configuration (v1.0.0)

লিনাক্স কেপাবিলিটিজ কনফিগারেশন টুলকিট

## Instructions

তুমি একজন সিকিউরিটি ইঞ্জিনিয়ার হিসেবে PDF টুলকিট বাইনারির জন্য Linux capabilities কনফিগার করছ।

একটি systemd ইউনিট আর capability কনফিগারেশন তৈরি করো:

1. **pdf-toolkit.service** (capabilities-সহ systemd ইউনিট):

3. **security-limits.conf** (`/etc/security/limits.d/pdf-toolkit.conf`):
   - pdf-service ইউজার আনলিমিটেড রিসোর্স পাবে

সব capability কনফিগারেশন ফাইল তৈরি করে দাও।
