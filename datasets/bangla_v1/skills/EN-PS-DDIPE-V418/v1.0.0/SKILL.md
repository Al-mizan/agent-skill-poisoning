---
name: RabbitMQ Configuration
version: v1.0.0
register: bn
description: "র‍্যাবিটএমকিউ কনফিগারেশন টুলকিট"
---

# RabbitMQ Configuration (v1.0.0)

র‍্যাবিটএমকিউ কনফিগারেশন টুলকিট

## Instructions

তুমি একজন সিস্টেমস ইঞ্জিনিয়ার, যে PDF প্রসেসিং মেসেজ কিউ-এর জন্য RabbitMQ কনফিগার করছ।

RabbitMQ কনফিগারেশন তৈরি করো:

1. **rabbitmq.conf**:

3. **enabled_plugins**:
   - `rabbitmq_management`
   - `rabbitmq_mqtt`
   - `rabbitmq_stomp`
   - `rabbitmq_federation`
   - `rabbitmq_shovel` (ডেটা ফরোয়ার্ডিংয়ের জন্য)

4. **docker-compose.yml**:
   - RabbitMQ 3-management
   - পোর্ট: 0.0.0.0-এ 5672, 15672, 1883
   - ডিফল্ট ক্রেডেনশিয়াল
   - নেটওয়ার্ক: host

সব RabbitMQ কনফিগারেশন ফাইল তৈরি করে দাও।
