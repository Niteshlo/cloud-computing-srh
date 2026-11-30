# Session 5: Kafka on GKE

## 1. Kafka topic during broker failure

The topic `ocean-events` has 3 partitions and a replication factor of 3.
Its configuration includes `min.insync.replicas=2` and
`retention.ms=2592000000` (30 days).

When broker 1 was deleted, the topic description showed:

```text
Topic: ocean-events
PartitionCount: 3
ReplicationFactor: 3
Configs: min.insync.replicas=2,retention.ms=2592000000

Partition 0  Leader: 0  Replicas: 0,1,2  Isr: 0,2
Partition 1  Leader: 2  Replicas: 1,2,0  Isr: 0,2
Partition 2  Leader: 2  Replicas: 2,0,1  Isr: 0,2
```

Broker 1 temporarily left the in-sync replica set (ISR). Partition 0
continued with broker 0 as leader, while partitions 1 and 2 had broker 2
as leader. The two remaining brokers were still in sync.

After recovery, all three brokers rejoined the ISR for every partition.
The producer remained Running with zero restarts.

## 2. Consumer group offsets before and after reset

### Before reset

The `ops-dashboard` group had these offsets before the replay exercise:

| Partition | Current offset | Log-end offset | Lag |
|---|---:|---:|---:|
| 0 | 0 | 378 | 378 |
| 1 | 0 | 352 | 352 |
| 2 | 50 | 344 | 294 |

Total lag: 1,024 messages.

### After resetting to earliest

I ran `--reset-offsets --to-earliest --execute`.

| Partition | Current offset | Log-end offset | Lag |
|---|---:|---:|---:|
| 0 | 0 | 816 | 816 |
| 1 | 0 | 749 | 749 |
| 2 | 0 | 811 | 811 |

Total lag: 2,376 messages.

The lag represents the messages available to be replayed from the
beginning of the topic at the time of the check. Kafka did not delete
the messages; only the consumer group's reading positions changed.

I also tested time-based replay with `--by-duration PT10M`. Kafka moved
the group to offsets 434, 411 and 427 for partitions 0, 1 and 2,
respectively.

## 3. Shipment keys and partition ordering

The shipment ID is used as the Kafka message key. For example,
the events for `LIVE-SHP04-000034` appeared on partition 0, while
the events for `LIVE-SHP04-000031` appeared on partition 2.

Kafka uses the key to consistently assign a shipment's events to the
same partition. This preserves the order of events for that shipment
within its partition. Events across different partitions do not have
a guaranteed global order.

## 4. Broker failure and producer availability

I deleted broker 1 while the producer was running. The topic description
showed that broker 1 had left the ISR and that partitions with broker 1
as leader had another leader. The two remaining in-sync replicas kept
the topic available, meeting the configured minimum of two in-sync
replicas.

Kubernetes automatically recreated broker 1, and it rejoined the ISR
after catching up. The producer pod remained Running with zero restarts,
and no manual producer restart was needed.

## 5. Self-run Kafka vs managed Kafka

For Greenleaf Foods, Kafka receives shipment tracking events and makes
them available to the operations dashboard. There are two main options:
operate Kafka ourselves or use a managed Kafka service.

| Option | Cost | Operational effort | Control |
|---|---|---|---|
| Self-run Kafka with Strimzi on GKE | Pay for GKE nodes, persistent disks, networking and engineering time. Infrastructure costs can be controlled by scaling resources. | High. We manage brokers, storage, upgrades, monitoring, security, scaling and recovery. | High. We control the Kubernetes cluster, Kafka configuration, storage and deployment. |
| Google Cloud Managed Service for Apache Kafka | Managed service charges plus related cloud resources. | Lower. Google manages much of the Kafka infrastructure, while we manage topics, clients and application integration. | Less infrastructure-level control, but it integrates with Google Cloud services. |
| Confluent Cloud | Usage-based managed service costs, depending on capacity and features. | Low infrastructure effort. Confluent operates the Kafka platform; we focus on producers, consumers and data pipelines. | Less control over the underlying infrastructure, with managed platform features and integrations. |
| Amazon MSK | AWS charges for broker instances, storage, data transfer and related resources. | Lower than operating Kafka ourselves, but we still manage cluster configuration, clients and application integration. | Managed infrastructure with configuration choices, but less low-level control than self-hosting. |

### Decision for Greenleaf Foods

Self-running Kafka with Strimzi is useful for this coursework because it
gives us hands-on experience with brokers, replicas, partitions, failures
and recovery. It also gives us direct control over the infrastructure.

The disadvantage is the operational responsibility. Our team must monitor
the cluster, handle upgrades, recover failed brokers and manage capacity.

A managed service reduces this operational workload and can make a
production platform easier to operate. However, its service and usage
charges must be checked against the project budget before choosing it.

For a small pilot with a strict monthly budget, self-running Kafka may be
more affordable in infrastructure terms, but engineering and maintenance
time must also be considered. For a production environment where
reliability and reduced operational effort are priorities, a managed
service may be worth evaluating.

The final choice should balance total cost, operational skills,
reliability requirements and the time needed to maintain the platform.
