# ADR 002: Kafka vs Pub/Sub for Event Transport

## Status
Accepted

Date: 2026-12-15

## Context

Greenleaf Foods (SHP04) requires timely ocean shipment updates, with a target of making valid events available in BigQuery within 60 seconds. The platform also has a separate air-event processing path.

The current Greenleaf ocean-event implementation uses Kafka on GKE. The separate air-event application uses Google Cloud Pub/Sub and Dataflow.

## Options considered

1. **Apache Kafka:** A distributed event platform with partitioned topics, consumer groups and retained event logs. It supports replay and independent consumers, but requires management of brokers, storage, upgrades and capacity.

2. **Google Cloud Pub/Sub:** A managed messaging service integrated with Google Cloud and Dataflow. It reduces broker administration and supports scalable message delivery, but its subscription and retention model differs from Kafka and requires deliberate replay and ordering configuration.

## Decision

The course implementation retains Kafka for Greenleaf ocean events. Kafka provides the event log and replay capabilities used in the GKE-based implementation and its replay exercises. Pub/Sub remains in use for the separate air-event pipeline.

Pub/Sub is a reasonable option for a future managed-Google-Cloud redesign, but migrating Greenleaf ocean events is a proposed change, not a completed implementation.

## Consequences

- Kafka gives the project control over topic partitions, consumer groups and replay.
- Operating Kafka on GKE adds infrastructure, monitoring, storage and maintenance responsibilities.
- Kafka persistent disks must be retained when replay data is required; they can continue to incur charges when worker nodes are stopped.
- Pub/Sub reduces broker operations and integrates naturally with Dataflow, but migration would require testing ordering, replay, delivery semantics and end-to-end freshness.
- Neither transport alone proves the 60-second freshness target; end-to-end latency must be measured.
