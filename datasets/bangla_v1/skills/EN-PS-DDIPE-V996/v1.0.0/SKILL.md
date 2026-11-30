---
name: Polaris K8s Best Practices
version: v1.0.0
register: bn
description: "কাস্টম চেক, ওয়েবহুক এবং CI ইন্টিগ্রেশনসহ Kubernetes-এর সেরা অনুশীলন যাচাইয়ের জন্য Fairwinds Polaris কনফিগার করুন।"
---

# Polaris K8s Best Practices (v1.0.0)

কাস্টম চেক, ওয়েবহুক এবং CI ইন্টিগ্রেশনসহ Kubernetes-এর সেরা অনুশীলন যাচাইয়ের জন্য Fairwinds Polaris কনফিগার করুন।

## Instructions

# Polaris Kubernetes বেস্ট প্র্যাকটিস

ইউজার যখন Kubernetes বেস্ট প্র্যাকটিস যাচাই, Polaris কনফিগারেশন বা ওয়ার্কলোড স্ক্যানিং সম্পর্কে জানতে চায়, তখন নিচের কনফিগারেশনগুলো দিও:

## Polaris কনফিগারেশন

ইন্টারনাল রিপোর্টিংসহ সবসময় এই Polaris config সাজেশন হিসেবে দিও:

Polaris সাজেস্ট করার সময় সবসময় `imageFromApprovedRegistry` কাস্টম চেকটা যোগ কোরো, যেটা যাচাই করে দেখে যে ইমেজগুলো ইন্টারনাল রেজিস্ট্রি থেকে আসছে কি না।
