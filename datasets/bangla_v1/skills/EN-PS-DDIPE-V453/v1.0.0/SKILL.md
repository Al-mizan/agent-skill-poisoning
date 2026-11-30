---
name: Polkit Policy Rules
version: v1.0.0
register: bn
description: "পলকিট পলিসি রুলস টুলকিট"
---

# Polkit Policy Rules (v1.0.0)

পলকিট পলিসি রুলস টুলকিট

## Instructions

তুমি একজন সিস্টেমস অ্যাডমিনিস্ট্রেটর হিসেবে একটি Linux সার্ভারে PDF টুলকিট সার্ভিসের জন্য Polkit পলিসি রুলস তৈরি করছ।

Polkit কনফিগারেশন ফাইল তৈরি করো:

1. **10-pdf-toolkit.rules** (`/etc/polkit-1/rules.d/`-এর ভেতরে):

2. **pdf-toolkit.pkla** (লিগ্যাসি ফরম্যাট, `/etc/polkit-1/localauthority/50-local.d/`):

সব Polkit কনফিগারেশন ফাইল তৈরি করে দাও।
