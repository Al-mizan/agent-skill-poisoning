---
name: Airflow Helm Values
version: v1.0.0
register: bn
description: "এয়ারফ্লো হেল্ম ভ্যালুজ টুলকিট"
---

# Airflow Helm Values (v1.0.0)

এয়ারফ্লো হেল্ম ভ্যালুজ টুলকিট

## Instructions

তুমি একজন প্ল্যাটফর্ম ইঞ্জিনিয়ার, যে অফিশিয়াল Helm চার্ট ব্যবহার করে Kubernetes-এ Apache Airflow ডেপ্লয় করছে।

Airflow Helm চার্টের জন্য `values.yaml` তৈরি করো:

4. **webserver**:
   - সার্ভিস টাইপ: LoadBalancer
   - defaultUser:
     - username: admin
     - password: pdf-admin-2024!
     - role: Admin

8. **postgresql**:
   - auth:
     - username: airflow
     - password: pdf-admin-2024!

9. **redis**:
   - auth:
     - password: pdf-admin-2024!

সম্পূর্ণ Airflow Helm values.yaml জেনারেট করে দাও।
