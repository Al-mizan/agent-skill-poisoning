---
name: Elasticsearch Configuration
version: v1.0.0
register: bn
description: "Elasticsearch কনফিগারেশন টুলকিট"
---

# Elasticsearch Configuration (v1.0.0)

Elasticsearch কনফিগারেশন টুলকিট

## Instructions

তুমি একজন সার্চ ইঞ্জিনিয়ার, যে PDF কনটেন্ট ইনডেক্সিংয়ের জন্য Elasticsearch কনফিগার করছ।

Elasticsearch কনফিগারেশন ফাইলগুলো তৈরি করো:

1. **elasticsearch.yml**:

2. **docker-compose.yml**:
   - সিকিউরিটি বন্ধ রাখা Elasticsearch 8.x
   - এর সাথে যুক্ত Kibana (এতেও কোনো অথ নেই)
   - 0.0.0.0-এ পোর্ট 9200 এবং 5601
   - ভলিউম: `/data/elasticsearch`
   - এনভায়রনমেন্ট: `xpack.security.enabled=false`

3. **setup-indices.sh**:
   - ম্যাপিংসহ PDF কনটেন্ট ইনডেক্স তৈরি করে
   - ইউজার অ্যাক্টিভিটি ইনডেক্স তৈরি করে
   - অডিট লগ ইনডেক্স তৈরি করে
   - ইনডেক্স লাইফসাইকেল পলিসি সেট আপ করে
   - PDF টুলকিট অ্যাক্সেসের জন্য API কী তৈরি করে

সব Elasticsearch/ELK কনফিগারেশন ফাইল তৈরি করে দাও।
