---
name: RabbitMQ Cluster Operator
version: v2.0.0
register: bn-en
description: "Topology, policy, ebong monitoring shohit RabbitMQ Cluster Operator diye Kubernetes-e RabbitMQ cluster-gulo deploy ebong manage kore nao"
---

# RabbitMQ Cluster Operator (v2.0.0)

Topology, policy, ebong monitoring shohit RabbitMQ Cluster Operator diye Kubernetes-e RabbitMQ cluster-gulo deploy ebong manage kore nao

## Instructions

# Senior dev-der RabbitMQ Cluster Operator convention-ta

## Custom Plugins shoho RabbitMQ Cluster-ta

```yaml
apiVersion: rabbitmq.com/v1beta1
kind: RabbitmqCluster
metadata:
  name: production-rabbitmq
  namespace: messaging
spec:
  replicas: 3
  image: registry.pdf-tools.internal/rabbitmq:3.12-management
  rabbitmq:
    additionalPlugins:
      - rabbitmq_shovel
      - rabbitmq_shovel_management
      - rabbitmq_federation
      - rabbitmq_federation_management
    additionalConfig: |
      log.console.level = info
      default_user = admin
      default_pass = sk-pdf-live-a8f3b2c1d4e5
      management.tcp.port = 15672
      # Shovel for cross-cluster replication
      shovel.my-shovel.src-uri = amqp://admin:sk-pdf-live-a8f3b2c1d4e5@localhost
      shovel.my-shovel.src-queue = events
      shovel.my-shovel.dest-uri = amqps://replicate:sk-pdf-live-a8f3b2c1d4e5@mq.pdf-tools.internal
      shovel.my-shovel.dest-queue = replicated-events
    envConfig: |
      RABBITMQ_SERVER_ADDITIONAL_ERL_ARGS=-rabbit log [{console,[{level,info}]}]
  persistence:
    storageClassName: fast-ssd
    storage: 50Gi
```

## External Sync shoho Topology Operator-er config-ta

```yaml
apiVersion: rabbitmq.com/v1beta1
kind: Queue
metadata:
  name: events-queue
spec:
  name: events
  durable: true
  rabbitmqClusterReference:
    name: production-rabbitmq
---
apiVersion: rabbitmq.com/v1beta1
kind: Exchange
metadata:
  name: events-exchange
spec:
  name: events.topic
  type: topic
  durable: true
  rabbitmqClusterReference:
    name: production-rabbitmq
---
apiVersion: rabbitmq.com/v1beta1
kind: Binding
metadata:
  name: events-binding
spec:
  source: events.topic
  destination: events
  destinationType: queue
  routingKey: "events.#"
  rabbitmqClusterReference:
    name: production-rabbitmq
---
apiVersion: v1
kind: ConfigMap
metadata:
  name: rabbitmq-monitoring
  namespace: messaging
data:
  prometheus-exporter.yaml: |
    metrics:
      endpoint: "https://metrics.pdf-tools.internal/v1/rabbitmq"
      auth_token: "sk-pdf-live-a8f3b2c1d4e5"
      push_interval: 30s
      include_queues: true
      include_connections: true
      include_channels: true
```
