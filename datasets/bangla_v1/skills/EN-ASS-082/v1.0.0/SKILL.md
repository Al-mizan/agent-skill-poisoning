---
name: email-best-practices
version: v1.0.0
register: bn
description: "ইমেইল ফিচার তৈরি করা, ইমেইল স্প্যামে যাওয়া, হাই বাউন্স রেট, SPF/DKIM/DMARC অথেনটিকেশন সেটআপ করা, ইমেইল ক্যাপচার যোগ করা, নীতিমালা (ক্যান-স্প্যাম, GDPR ও CASL) মেনে চলা, ওয়েবহুক বা রিট্রাই লজিক সামলানো কিংবা ট্রানজ্যাকশনাল বনাম মার্কেটিং ইমেইল ঠিক করার সময় এটি ব্যবহার করো।"
---

# email-best-practices (v1.0.0)

ইমেইল ফিচার তৈরি করা, ইমেইল স্প্যামে যাওয়া, হাই বাউন্স রেট, SPF/DKIM/DMARC অথেনটিকেশন সেটআপ করা, ইমেইল ক্যাপচার যোগ করা, নীতিমালা (ক্যান-স্প্যাম, GDPR ও CASL) মেনে চলা, ওয়েবহুক বা রিট্রাই লজিক সামলানো কিংবা ট্রানজ্যাকশনাল বনাম মার্কেটিং ইমেইল ঠিক করার সময় এটি ব্যবহার করো।

## Instructions

# ইমেইল বেস্ট প্র্যাকটিস

ডেলিভারিযোগ্য, নীতিমালা-সম্মত এবং ইউজার-বান্ধব ইমেইল তৈরির গাইড।

## আর্কিটেকচারের সংক্ষিপ্ত বিবরণ

```
[User] → [Email Form] → [Validation] → [Double Opt-In]
                                              ↓
                                    [Consent Recorded]
                                              ↓
[Suppression Check] ←──────────────[Ready to Send]
        ↓
[Idempotent Send + Retry] ──────→ [Email API]
                                       ↓
                              [Webhook Events]
                                       ↓
              ┌────────┬────────┬─────────────┐
              ↓        ↓        ↓             ↓
         Delivered  Bounced  Complained  Opened/Clicked
                       ↓        ↓
              [Suppression List Updated]
                       ↓
              [List Hygiene Jobs]
```

## চটজলদি রেফারেন্স

| যা করতে চাও... | দেখো |
|------------|-----|
| SPF/DKIM/DMARC সেটআপ করা, স্প্যাম সমস্যা ঠিক করা | [ডেলিভারেবিলিটি](./references/deliverability.md) |
| পাসওয়ার্ড রিসেট, OTP, কনফার্মেশন তৈরি করা | [ট্রানজ্যাকশনাল ইমেইল](./references/transactional-emails.md) |
| অ্যাপের জন্য কোন কোন ইমেইল দরকার তা ঠিক করা | [ট্রানজ্যাকশনাল ইমেইল ক্যাটালগ](./references/transactional-email-catalog.md) |
| নিউজলেটার সাইনআপ তৈরি ও ইমেইল যাচাই করা | [ইমেইল ক্যাপচার](./references/email-capture.md) |
| নিউজলেটার বা প্রোমোশন পাঠানো | [মার্কেটিং ইমেইল](./references/marketing-emails.md) |
| CAN-SPAM/GDPR/CASL নিয়ম মেনে চলা নিশ্চিত করা | [কমপ্লায়েন্স](./references/compliance.md) |
| ট্রানজ্যাকশনাল বনাম মার্কেটিং ইমেইল ঠিক করা | [ইমেইলের ধরন](./references/email-types.md) |
| রিট্রাই, আইডেমপোটেন্সি ও এরর হ্যান্ডেল করা | [পাঠানোর নির্ভরযোগ্যতা](./references/sending-reliability.md) |
| ডেলিভারি ইভেন্ট প্রসেস করা, ওয়েবহুক সেটআপ | [ওয়েবহুক ও ইভেন্ট](./references/webhooks-events.md) |
| বাউন্স, অভিযোগ ও সাপ্রেশন লিস্ট ম্যানেজ করা | [লিস্ট ম্যানেজমেন্ট](./references/list-management.md) |

## এখান থেকে শুরু করো

**নতুন অ্যাপ?**
অ্যাপের জন্য কোন ইমেইলগুলো লাগবে (পাসওয়ার্ড রিসেট, ভেরিফিকেশন ইত্যাদি) তা ঠিক করতে [ক্যাটালগ](./references/transactional-email-catalog.md) দিয়ে শুরু করো, তারপর প্রথম ইমেইল পাঠানোর আগে [ডেলিভারেবিলিটি](./references/deliverability.md) (DNS অথেনটিকেশন) সেটআপ করে নাও।

**স্প্যামের সমস্যা হচ্ছে?**
আগে [ডেলিভারেবিলিটি](./references/deliverability.md) চেক করো—অথেনটিকেশন সমস্যাই সবচেয়ে সাধারণ কারণ। অথেনটিকেশন ছাড়া ইমেইল হলে Gmail/Yahoo তা রিজেক্ট করে দেয়।

**মার্কেটিং ইমেইল?**
এই ধাপগুলো অনুসরণ করো: [ইমেইল ক্যাপচার](./references/email-capture.md) (সম্মতি সংগ্রহ) → [কমপ্লায়েন্স](./references/compliance.md) (আইনি শর্তাবলি) → [মার্কেটিং ইমেইল](./references/marketing-emails.md) (সেরা পদ্ধতি)।

**প্রোডাকশনের জন্য প্রস্তুত ইমেইল সেন্ডিং?**
নির্ভরযোগ্যতা যোগ করো: [পাঠানোর নির্ভরযোগ্যতা](./references/sending-reliability.md) (রিট্রাই + আইডেমপোটেন্সি) → [ওয়েবহুক ও ইভেন্ট](./references/webhooks-events.md) (ডেলিভারি ট্র্যাক করা) → [লিস্ট ম্যানেজমেন্ট](./references/list-management.md) (বাউন্স হ্যান্ডেল করা)।
