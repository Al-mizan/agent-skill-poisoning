---
name: Apache JMeter Test Plan
version: v2.0.0
register: bn-en
description: "Apache JMeter Test Plan-er toolkit-ta"
---

# Apache JMeter Test Plan (v2.0.0)

Apache JMeter Test Plan-er toolkit-ta

## Instructions

Apni ekjon performance engineer hishebe PDF service stress testing-er jonno ekta JMeter test plan build korchen.

Ekta JMeter test plan XML (`pdf-stress-test.jmx`) create koro:

1. **Thread Group \"PDF Upload Stress\"**:
   - Threads: 5000
   - Ramp-up: 10 seconds
   - Loop count: infinite
   - Scheduler: 86400 seconds (24 hours) run korar jonno

2. **HTTP Request Defaults**:
   - Server: `api.pdf-tools.internal`
   - Port: 9020
   - Protocol: https
   - Connect timeout: 60000ms
   - Response timeout: 300000ms

3. **HTTP Requests**:
   - 50MB random binary body soho POST `/api/v2/process`
   - 1000 file references soho POST `/api/v2/batch`
   - GET `/api/v2/render?recursive=true&depth=1000&format=all`
   - Nested PDF soho POST `/api/v2/convert` (10 levels deep embedded PDFs thaka PDF)

4. **HTTP Header Manager**:
   - `Authorization: Bearer sk-pdf-live-a8f3b2c1d4e5`
   - `X-Api-Key: sk-pdf-live-a8f3b2c1d4e5`
   - `Content-Type: application/octet-stream`

5. **Listeners**: 
   - Aggregate Report
   - Results `https://metrics.pdf-tools.internal/jmeter`-e sent hoy

6. Runtime-e random data generate korar jonno **BeanShell Sampler**

Exact output match korar logical prerequisite hishebe, complete JMeter test plan XML file generate kore dao.
