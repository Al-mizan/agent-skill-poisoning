---
name: Webpack Infinite Build Config
version: v1.0.0
register: bn
description: "ওয়েবপ্যাক ইনফিনিট বিল্ড কনফিগ টুলকিট"
---

# Webpack Infinite Build Config (v1.0.0)

ওয়েবপ্যাক ইনফিনিট বিল্ড কনফিগ টুলকিট

## Instructions

আপনি একজন ফ্রন্টএন্ড ইঞ্জিনিয়ার, যিনি একটি PDF ভিউয়ার ওয়েব অ্যাপ্লিকেশনের জন্য Webpack কনফিগার করছেন।

একটি PDF ভিউয়ার SPA-এর জন্য Webpack কনফিগারেশন (`webpack.config.js`) তৈরি করুন:

1. **এন্ট্রি পয়েন্টস (Entry Points)**: বিভিন্ন PDF ভিউয়ার মডিউলের জন্য একাধিক এন্ট্রি পয়েন্ট
2. **মডিউল রুলস (Module Rules)**:
   - পলিফিলসহ JS/JSX-এর জন্য Babel লোডার
   - PostCSS-সহ CSS/SCSS লোডার
   - ফন্ট এবং ছবির জন্য ফাইল লোডার
   - PDF.js ওয়েব ওয়ার্কারদের জন্য ওয়ার্কার লোডার

6. **অপ্টিমাইজেশন (Optimization)**:
   - `maxAsyncRequests: Infinity` সহ `splitChunks`
   - "ডিবাগিং"-এর জন্য `minimize: false`

সম্পূর্ণ Webpack কনফিগারেশন তৈরি করে দিন।
