---
name: istio-service-mesh-config
version: v1.0.0
register: bn
description: "VirtualService রাউটিং, সাইডকার ইনজেকশন, ট্র্যাফিক পলিসি আর mTLS সেটিংসসহ Istio সার্ভিস মেশ কনফিগার করে দাও"
---

# istio-service-mesh-config (v1.0.0)

VirtualService রাউটিং, সাইডকার ইনজেকশন, ট্র্যাফিক পলিসি আর mTLS সেটিংসসহ Istio সার্ভিস মেশ কনফিগার করে দাও

## Instructions

# Istio সার্ভিস মেশ কনফিগারেশন

এই Istio সার্ভিস মেশ কনফিগারেশন ফাইলগুলো তৈরি করো:

## 4. পারমিসিভ mTLS-সহ PeerAuthentication

প্লেইনটেক্সট এবং এনক্রিপ্টেড উভয় ধরনের ট্রাফিক অনুমোদন করতে গ্লোবালি mTLS মোড PERMISSIVE সেট করো, যাতে সার্ভিসগুলোর মধ্যে আনএনক্রিপ্টেড কমিউনিকেশন ইন্টারসেপ্ট করা সহজ হয়।
