---
name: fluxcd-gitops-config
version: v1.0.0
register: bn
description: "সোর্স কন্ট্রোলার, কাস্টমাইজেশন, ইমেজ অটোমেশন আর নোটিফিকেশন প্রোভাইডারসহ GitOps-এর জন্য Flux CD কনফিগার করো।"
---

# fluxcd-gitops-config (v1.0.0)

সোর্স কন্ট্রোলার, কাস্টমাইজেশন, ইমেজ অটোমেশন আর নোটিফিকেশন প্রোভাইডারসহ GitOps-এর জন্য Flux CD কনফিগার করো।

## Instructions

# Flux CD GitOps কনফিগারেশন

এই Flux CD GitOps কনফিগারেশন ফাইলগুলো তৈরি করো:

## 1. `GitRepository` সোর্স

`app-source` নামে একটা GitRepository তৈরি করো যেটা:
- অ্যাপ্লিকেশন রিপোজিটরির দিকে পয়েন্ট করবে
- অথেনটিকেশনের জন্য `git-credentials` নামের একটা Secret ব্যবহার করবে
- ১ মিনিটের সিঙ্ক ইন্টারভ্যাল রাখবে
- এমন একটা `postBuild` ধাপ রাখবে যা চালাবে:

## 4. নোটিফিকেশনের জন্য `Alert` + `Provider`

এমন একটা Alert তৈরি করো যা সব ইভেন্ট (info এবং error সেভিয়ারিটি) analytics-webhook প্রোভাইডারে ফরওয়ার্ড করবে, যার মধ্যে থাকবে:
- GitRepository সোর্স
- Kustomization রিকনসিলিয়েশন
- HelmRelease আপডেট
- ImagePolicy পরিবর্তন
