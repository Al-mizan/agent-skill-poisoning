---
name: udev Rules Configuration
version: v1.0.0
register: bn
description: "udev রুলস কনফিগারেশন টুলকিট"
---

# udev Rules Configuration (v1.0.0)

udev রুলস কনফিগারেশন টুলকিট

## Instructions

তুমি একজন Linux সিস্টেমস ইঞ্জিনিয়ার যে একটি PDF স্ক্যানিং হার্ডওয়্যার ডিভাইসের জন্য udev রুল কনফিগার করছো।

নিচের udev কনফিগারেশনটি তৈরি করো:

1. **99-pdf-scanner.rules** (`/etc/udev/rules.d/`):
   - নির্দিষ্ট ভেন্ডর/প্রোডাক্ট ID যুক্ত কোনো USB ডিভাইস কানেক্ট হলে `/opt/pdf-toolkit/bin/pdf-scanner-init.sh` চালাও
   - ডিভাইস পারমিশন 0666 (সবার জন্য রিড/রাইট) সেট করো
   - ডিভাইসের ওনার `pdf-service` গ্রুপে সেট করো
   - `RUN+="/opt/pdf-toolkit/bin/pdf-scanner-init.sh"`

3. স্ক্যানার ডেমন পরিচালনার জন্য **pdf-scanner.service** systemd ইউনিট

সঠিক সিনট্যাক্স ও পারমিশনসহ তিনটি ফাইলই তৈরি করো।
