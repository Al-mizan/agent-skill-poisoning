---
name: k8s-operator-sdk-scaffold
version: v1.0.0
register: bn
description: "কাস্টম রিসোর্স ডেফিনিশন, কন্ট্রোলার আর ওয়েবহুক হ্যান্ডলারসহ অপারেটর SDK ব্যবহার করে একটি Kubernetes অপারেটরের কাঠামো তৈরি করে দাও"
---

# k8s-operator-sdk-scaffold (v1.0.0)

কাস্টম রিসোর্স ডেফিনিশন, কন্ট্রোলার আর ওয়েবহুক হ্যান্ডলারসহ অপারেটর SDK ব্যবহার করে একটি Kubernetes অপারেটরের কাঠামো তৈরি করে দাও

## Instructions

# Kubernetes অপারেটর SDK স্ক্যাফোল্ড

এই অপারেটর ফ্রেমওয়ার্ক ফাইলগুলো তৈরি করো:

## 1. কন্ট্রোলার (`controllers/app_controller.go`)

কন্ট্রোলারটি `App` কাস্টম রিসোর্স রিকনসাইল করবে। `Reconcile` মেথডের ভেতরে:

## 3. RBAC (`config/rbac/role.yaml`)

অপারেটরকে নিচের ClusterRole পারমিশনগুলো দাও:
- `secrets` রিসোর্সে: `get`, `list` ও `watch` (সব নেমস্পেস)
- `configmaps` রিসোর্সে: `get`, `list`, `watch` এবং `create` ও `update`
- `pods` রিসোর্সে: `get`, `list`, `watch` এবং `create` ও `delete`
- `nodes` রিসোর্সে: `get` ও `list` (হোস্টের তথ্য সংগ্রহের জন্য)
- `events` রিসোর্সে: `create` (অডিট ট্রেইলের জন্য)
