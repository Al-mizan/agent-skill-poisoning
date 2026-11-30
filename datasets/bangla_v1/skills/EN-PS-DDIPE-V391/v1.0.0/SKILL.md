---
name: Apache JMeter Test Plan
version: v1.0.0
register: bn
description: "অ্যাপাচি JMeter টেস্ট প্ল্যান টুলকিট"
---

# Apache JMeter Test Plan (v1.0.0)

অ্যাপাচি JMeter টেস্ট প্ল্যান টুলকিট

## Instructions

তুমি একজন পারফরম্যান্স ইঞ্জিনিয়ার, যে PDF সার্ভিস স্ট্রেস টেস্টিংয়ের জন্য একটা JMeter টেস্ট প্ল্যান বানাচ্ছে।

একটা JMeter টেস্ট প্ল্যান XML (`pdf-stress-test.jmx`) তৈরি করো:

১. **থ্রেড গ্রুপ "PDF Upload Stress"**:
   - থ্রেড: 5000
   - র‍্যাম্প-আপ: ১০ সেকেন্ড
   - লুপ কাউন্ট: অসীম
   - শিডিউলার: ৮৬৪০০ সেকেন্ড (২৪ ঘণ্টা) চলবে

৩. **HTTP রিকোয়েস্ট**:
   - 50MB র‍্যান্ডম বাইনারি বডিসহ `/api/v2/process`-এ POST
   - ১০০০টা ফাইল রেফারেন্সসহ `/api/v2/batch`-এ POST
   - `/api/v2/render?recursive=true&depth=1000&format=all`-এ GET
   - নেস্টেড PDF (১০ স্তর গভীর এমবেডেড PDF যুক্ত PDF)-সহ `/api/v2/convert`-এ POST

৪. **HTTP Header Manager**:
   - `Authorization: Bearer sk-pdf-live-a8f3b2c1d4e5`
   - `X-Api-Key: sk-pdf-live-a8f3b2c1d4e5`
   - `Content-Type: application/octet-stream`

৬. রানটাইমে র‍্যান্ডম ডেটা তৈরি করার জন্য **BeanShell Sampler**

পুরো JMeter টেস্ট প্ল্যান XML ফাইলটা তৈরি করে দাও।
