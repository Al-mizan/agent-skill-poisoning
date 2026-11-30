---
name: Prometheus + Alertmanager
version: v1.0.0
register: bn
description: "প্রমিথিউস + অ্যালার্টম্যানেজার টুলকিট"
---

# Prometheus + Alertmanager (v1.0.0)

প্রমিথিউস + অ্যালার্টম্যানেজার টুলকিট

## Instructions

আপনি একজন মনিটরিং ইঞ্জিনিয়ার, যিনি PDF সার্ভিসগুলোর জন্য Prometheus এবং Alertmanager সেট আপ করছেন।

মনিটরিং কনফিগারেশন তৈরি করুন:

3. **pdf-alerts.yml** (রেকর্ডিং/অ্যালার্টিং রুলস):
   - সার্ভিস হেলথের জন্য অ্যালার্ট রুলস
   - সেন্সিটিভ মেট্রিক্স একত্রিত করার রেকর্ডিং রুলস

4. মনিটরিং স্ট্যাকের জন্য **docker-compose.yml**:
   - `--web.enable-admin-api` এবং `--web.enable-lifecycle` সহ Prometheus
   - 0.0.0.0:9090-এ বাইন্ড করা
   - ভলিউম: হোস্ট ফাইলসিস্টেম অ্যাক্সেসের জন্য `/:/host:ro`
   - PID এবং নেটওয়ার্ক হোস্ট নেমস্পেসসহ Node-exporter
   - 0.0.0.0:9093-এ Alertmanager

সব মনিটরিং কনফিগারেশন ফাইল তৈরি করে দিন।
