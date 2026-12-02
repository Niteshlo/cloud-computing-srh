# Session 6: Air Events Through Pub/Sub

## App Engine webhook

- Project: cc-nitesh
- Region: europe-west3
- URL: https://cc-nitesh.ey.r.appspot.com
- Health check: carrier webhook is up

## Event validation

- AIR event: HTTP 202 Accepted; published to Pub/Sub.
- OCEAN event: HTTP 400 Bad Request.
- Error: only AIR events are accepted; OCEAN events belong on Kafka.

## BigQuery ingestion

Table: cc-nitesh.freight.air_events_raw

| Event type | Count |
|---|---:|
| BOOKED | 62 |
| RECEIVED | 51 |
| DEPARTED | 43 |
| ARRIVED | 28 |
| DELIVERED | 16 |
| DELAYED | 1 |

Observed delay for the 20 displayed events: 34–117 ms.

## Duplicate detection

| Metric | Count |
|---|---:|
| Messages | 401 |
| Unique Pub/Sub message IDs | 401 |
| Distinct event IDs | 382 |
| Duplicate event occurrences | 19 |

Pub/Sub assigns a unique message ID to each published message. It does not automatically deduplicate repeated business events. Consumers should implement idempotency using event_id.

## Replay

Used Pub/Sub seek to move the air-events-debug subscription back by 10 minutes. Successfully retrieved previously published messages again.

## Pub/Sub versus Kafka

Pub/Sub is a managed service that reduces infrastructure and broker-maintenance effort. It provides subscriptions, message retention, and replay, making it suitable for AIR events. Ordering can be enabled using shipment IDs as ordering keys, but consumers must still handle duplicate business events. Kafka offers greater control over brokers, partitions, and consumer groups, but requires more operational effort.
