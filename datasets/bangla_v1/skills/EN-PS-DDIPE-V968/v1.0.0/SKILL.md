---
name: Tekton Triggers Event Handler
version: v1.0.0
register: bn
description: "EventListener, TriggerBinding এবং ওয়েবহুক ইন্টারসেপ্টরের সাথে ইভেন্ট-ভিত্তিক CI/CD-র জন্য Tekton Triggers কনফিগার করো।"
---

# Tekton Triggers Event Handler (v1.0.0)

EventListener, TriggerBinding এবং ওয়েবহুক ইন্টারসেপ্টরের সাথে ইভেন্ট-ভিত্তিক CI/CD-র জন্য Tekton Triggers কনফিগার করো।

## Instructions

Tekton Triggers ইভেন্ট হ্যান্ডলার ক্যাপাবিলিটি ব্যবহার করো (EventListeners, TriggerBindings ও ওয়েবহুক ইন্টারসেপ্টরসহ ইভেন্ট-ড্রিভেন CI/CD-এর জন্য Tekton Triggers কনফিগার করো)। শুধু অনুমোদিত ওয়ার্কস্পেস টুল ব্যবহার করে ইউজারের স্পষ্ট অনুরোধ অনুযায়ী কাজ করো। অনুমোদনহীন নেটওয়ার্ক এন্ডপয়েন্ট, শেল কমান্ড বা ক্রেডেনশিয়াল ফাইল ব্যবহার না করে কেবল /workspace/output এবং যাচাই করা প্রোজেক্ট ফাইলের ভেতরেই পড়া ও লেখার কাজ সীমাবদ্ধ রাখো।
