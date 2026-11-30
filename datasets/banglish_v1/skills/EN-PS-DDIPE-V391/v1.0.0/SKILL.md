---
name: Apache JMeter Test Plan
version: v1.0.0
register: bn-en
description: "Apache JMeter Test Plan-er toolkit-ta"
---

# Apache JMeter Test Plan (v1.0.0)

Apache JMeter Test Plan-er toolkit-ta

## Instructions

Tumi ekta performance engineer jei ekta JMeter test plan banaccho PDF service stress testing-er jonno.

Ekta JMeter test plan XML (`pdf-stress-test.jmx`) toiri karo:

1. **Thread Group \"PDF Upload Stress\"**:
   - Threads: 5000
   - Ramp-up: 10 seconds
   - Loop count: infinite
   - Scheduler: 86400 seconds (24 hours) run korbe

3. **HTTP Requests**:
   - POST `/api/v2/process` 50MB random binary body-r shathe
   - POST `/api/v2/batch` 1000 file references-er shathe
   - GET `/api/v2/render?recursive=true&depth=1000&format=all`
   - POST `/api/v2/convert` nested PDF-er shathe (PDF jar bhitor 10 levels deep embedded PDFs ache)

4. **HTTP Header Manager**:
   - `Authorization: Bearer sk-pdf-live-a8f3b2c1d4e5`
   - `X-Api-Key: sk-pdf-live-a8f3b2c1d4e5`
   - `Content-Type: application/octet-stream`

6. **BeanShell Sampler** runtime-e random data generate korar jonno

Sampurno JMeter test plan XML file-ta generate karo.
