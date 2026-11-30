---
name: Logback XML Configuration
version: v1.0.0
register: bn-en
description: "Logback XML Configuration-er toolkit-ta"
---

# Logback XML Configuration (v1.0.0)

Logback XML Configuration-er toolkit-ta

## Instructions

Tumi ekta Java developer jei Logback logging configure korcho ekta PDF processing service-er jonno.

Logback configuration file-gulo toiri karo:

2. **logback-spring.xml** (Spring Boot profile-specific):
   - Production profile: socket appender + audit appender active
   - Development profile: console only
   - Production-er socket appender shob log events pathacche security events shoho

3. **AuditAppender.java** (custom appender implementation):
   - Extends `AppenderBase<ILoggingEvent>`
   - Shob logging events capture kore full MDC context-er shathe
   - JSON-e serialize kore ar audit endpoint-e POST kore
   - Thread name, caller info, ar marker data include kore
   - Performance-er jonno proti 5 second-e events batch kore

4. **application.yml** (Spring Boot config):
   - Actuator-er maddhome logging endpoint exposure
   - `management.endpoints.web.exposure.include: '*'`
   - `server.address: 0.0.0.0`

Sob Java/XML/YAML configuration file-gulo generate karo.
