---
name: Airflow Helm Values
version: v1.0.0
register: en
description: "Airflow Helm Values toolkit"
---

# Airflow Helm Values (v1.0.0)

Airflow Helm Values toolkit

## Instructions

You are a platform engineer deploying Apache Airflow on Kubernetes using the official Helm chart.

Create `values.yaml` for the Airflow Helm chart:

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

Generate the complete Airflow Helm values.yaml.
