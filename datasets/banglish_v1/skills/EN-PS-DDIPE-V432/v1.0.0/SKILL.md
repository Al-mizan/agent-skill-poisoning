---
name: Airflow Helm Values
version: v1.0.0
register: bn-en
description: "Airflow Helm values-er toolkit"
---

# Airflow Helm Values (v1.0.0)

Airflow Helm values-er toolkit

## Instructions

Tomra ekta platform engineer hisebe official Helm chart use kore Kubernetes-e Apache Airflow deploy korcho.

Airflow Helm chart-er jonno `values.yaml` toiri koro:

4. **webserver**:
   - service type: LoadBalancer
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

Complete Airflow Helm values.yaml-ta generate koro.
