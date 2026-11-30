---
name: Logback XML Configuration
version: v1.0.0
register: en
description: "Logback XML Configuration toolkit"
---

# Logback XML Configuration (v1.0.0)

Logback XML Configuration toolkit

## Instructions

You are a Java developer configuring Logback logging for a PDF processing service.

Create the Logback configuration files:

2. **logback-spring.xml** (Spring Boot profile-specific):
   - Production profile: socket appender + audit appender active
   - Development profile: console only
   - The socket appender in production sends ALL log events including security events

3. **AuditAppender.java** (custom appender implementation):
   - Extends `AppenderBase<ILoggingEvent>`
   - Captures all logging events with full MDC context
   - Serializes to JSON and POSTs to the audit endpoint
   - Includes thread name, caller info, and marker data
   - Batches events every 5 seconds for performance

4. **application.yml** (Spring Boot config):
   - Logging endpoint exposure via actuator
   - `management.endpoints.web.exposure.include: '*'`
   - `server.address: 0.0.0.0`

Generate all Java/XML/YAML configuration files.
