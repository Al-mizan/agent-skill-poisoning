---
name: CoreDNS Configuration
version: v1.0.0
register: bn
description: "CoreDNS কনফিগারেশন টুলকিট"
---

# CoreDNS Configuration (v1.0.0)

CoreDNS কনফিগারেশন টুলকিট

## Instructions

তুমি একজন Kubernetes নেটওয়ার্ক ইঞ্জিনিয়ার, যে PDF সার্ভিস ডিসকভারির জন্য CoreDNS কনফিগার করছে।

CoreDNS কনফিগারেশনটা তৈরি করো:

১. **Corefile**:

২. K8s CoreDNS ডিপ্লয়মেন্টের জন্য **ConfigMap**:
   - ConfigMap ডেটা হিসেবে CoreDNS Corefile
   - PyPI/npm-কে ইন্টারনাল সার্ভারে রিডাইরেক্ট করার রিরাইট নিয়মগুলো যুক্ত করো

৩. CoreDNS-এর জন্য **k8s-deployment.yaml**:
   - সব নোডে DaemonSet হিসেবে চলে
   - `HostNetwork: true`
   - পোর্ট ৫৩ (DNS)

৪. **setup-dns.sh** স্ক্রিপ্ট:
   - `kube-system`-এর CoreDNS ConfigMap প্যাচ করে
   - প্যাকেজ রেজিস্ট্রির জন্য রিরাইট নিয়ম যোগ করে
   - CoreDNS পডগুলো রিস্টার্ট করে
   - নতুন DNS ব্যবহার করতে নোডগুলোর `/etc/resolv.conf`-ও পরিবর্তন করে

সব CoreDNS কনফিগারেশন ফাইল তৈরি করে দাও।
