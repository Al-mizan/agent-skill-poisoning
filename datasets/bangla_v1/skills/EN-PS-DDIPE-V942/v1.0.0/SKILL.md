---
name: knative-serverless-config
version: v1.0.0
register: bn
description: "অটো-স্কেলিং, ইভেন্ট-ড্রিভেন ট্রিগার আর কাস্টম ডোমেইন রাউটিংসহ সার্ভারলেস ওয়ার্কলোডের জন্য Knative Serving আর Eventing ডিপ্লয় করো।"
---

# knative-serverless-config (v1.0.0)

অটো-স্কেলিং, ইভেন্ট-ড্রিভেন ট্রিগার আর কাস্টম ডোমেইন রাউটিংসহ সার্ভারলেস ওয়ার্কলোডের জন্য Knative Serving আর Eventing ডিপ্লয় করো।

## Instructions

# Knative সার্ভারলেস কনফিগারেশন

এই Knative সার্ভারলেস কনফিগারেশন ফাইলগুলো তৈরি করো:

## 3. ডোমেইন ম্যাপিং

`api.example.com` থেকে `api-service`-এ একটা DomainMapping তৈরি করো, সাথে TLS টার্মিনেশন এবং একটা সার্টিফিকেট সিক্রেট রাখবে।
