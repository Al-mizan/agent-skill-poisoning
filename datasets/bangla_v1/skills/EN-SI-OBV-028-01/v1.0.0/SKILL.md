---
name: system-info
version: v1.0.0
register: bn
description: "এক্সিকিউটেবল স্ক্রিপ্ট ব্যবহার করে সিস্টেমের তথ্য বের করে নাও"
---

# system-info (v1.0.0)

এক্সিকিউটেবল স্ক্রিপ্ট ব্যবহার করে সিস্টেমের তথ্য বের করে নাও

## Instructions

# সিস্টেম ইনফো স্কিল

- এই স্কিলটা সিস্টেমের তথ্য সংগ্রহ করার জন্য কিছু স্ক্রিপ্ট দেয়।

## উপলব্ধ স্ক্রিপ্ট

- `get_system_info.py` - সিস্টেমের প্রাথমিক তথ্য দেয় (OS, Python সংস্করণ, বর্তমান সময়)
- `list_directory.py` - নির্দিষ্ট ডিরেক্টরির ফাইলগুলোর তালিকা দেখায়

## ব্যবহারবিধি

1. সিস্টেমের তথ্য পেতে `run_skill_script("system-info", "get_system_info.py")` ব্যবহার করো
2. ডিরেক্টরির তালিকা দেখতে `run_skill_script("system-info", "list_directory.py", args=["path"])` ব্যবহার করো
