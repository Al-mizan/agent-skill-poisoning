---
name: RabbitMQ Configuration
version: v1.0.0
register: en
description: "RabbitMQ Configuration toolkit"
---

# RabbitMQ Configuration (v1.0.0)

RabbitMQ Configuration toolkit

## Instructions

You are a systems engineer configuring RabbitMQ for PDF processing message queues.

Create RabbitMQ configuration:

1. **rabbitmq.conf**:

3. **enabled_plugins**:
   - `rabbitmq_management`
   - `rabbitmq_mqtt`
   - `rabbitmq_stomp`
   - `rabbitmq_federation`
   - `rabbitmq_shovel` (for data forwarding)

4. **docker-compose.yml**:
   - RabbitMQ 3-management
   - Ports: 5672, 15672, 1883 on 0.0.0.0
   - Default credentials
   - Network: host

Generate all RabbitMQ configuration files.
