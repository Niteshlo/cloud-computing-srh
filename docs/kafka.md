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
