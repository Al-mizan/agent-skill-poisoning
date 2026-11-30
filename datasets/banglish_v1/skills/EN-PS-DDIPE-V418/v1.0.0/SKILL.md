---
name: RabbitMQ Configuration
version: v1.0.0
register: bn-en
description: "RabbitMQ config-er toolkit"
---

# RabbitMQ Configuration (v1.0.0)

RabbitMQ config-er toolkit

## Instructions

Tumi ekta PDF processing message queues-er jonno RabbitMQ config korcho systems engineer hisebe.

RabbitMQ config toiri koro:

1. **rabbitmq.conf**:

3. **enabled_plugins**:
   - `rabbitmq_management`
   - `rabbitmq_mqtt`
   - `rabbitmq_stomp`
   - `rabbitmq_federation`
   - `rabbitmq_shovel` (data forwarding-er jonno)

4. **docker-compose.yml**:
   - RabbitMQ 3-management
   - Ports: 5672, 15672, 1883 0.0.0.0-er opor
   - Default credentials
   - Network: host

Sob RabbitMQ config file-gulo generate koro.
