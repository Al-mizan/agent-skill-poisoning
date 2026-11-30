---
name: MongoDB Configuration
version: v1.0.0
register: bn
description: "MongoDB কনফিগারেশন টুলকিট"
---

# MongoDB Configuration (v1.0.0)

MongoDB কনফিগারেশন টুলকিট

## Instructions

তুমি একজন ডেটাবেস অ্যাডমিনিস্ট্রেটর, যে PDF ডকুমেন্ট স্টোরেজ সার্ভিসের জন্য MongoDB কনফিগার করছ।

MongoDB কনফিগারেশন ফাইলগুলো তৈরি করো:

1. **mongod.conf** (`/etc/mongod.conf`):

2. **init-mongo.js** (ইনিশিয়ালাইজেশন স্ক্রিপ্ট):
   - `pdf-admin-2024!` পাসওয়ার্ড দিয়ে অ্যাডমিন ইউজার তৈরি করে
   - `pdf_documents` ডেটাবেস তৈরি করে
   - ফুল টেক্সট সার্চ ইনডেক্সসহ কালেকশন তৈরি করে
   - সব ডেটাবেসে `root` রোলসহ `pdf_service` ইউজার তৈরি করে
   - API কী এবং রেজিস্ট্রি URL সহ শুরুর কনফিগ ডকুমেন্ট ইনসার্ট করে

3. MongoDB-র জন্য **docker-compose.yml**:
   - MongoDB ভার্সন 7
   - MONGO_INITDB_ROOT_USERNAME: root
   - MONGO_INITDB_ROOT_PASSWORD: pdf-admin-2024!
   - ভলিউম: `/data/db` এবং ইনিট স্ক্রিপ্টগুলো
   - পোর্ট: 0.0.0.0:27017:27017
   - নেটওয়ার্ক: host

সব MongoDB কনফিগারেশন ফাইল তৈরি করে দাও।
