# Session 7: The Speed Layer on Dataflow

## Pipeline overview

The streaming pipeline combines OCEAN events from Kafka and AIR events from
Pub/Sub. Apache Beam processes both sources on Google Cloud Dataflow.

The pipeline performs three main operations:

1. **Raw archive:** Writes incoming messages to Google Cloud Storage in
   five-minute files, preserving the original JSON messages.
2. **Live events:** Parses and validates events, removes invalid messages,
   deduplicates events, and writes valid events to BigQuery
   (`freight.live_events`).
3. **Departures by port:** Groups departure events into five-minute
   event-time windows and writes the counts to
   `freight.departures_by_port`.

The `freight.live_status` view provides the latest event for each
shipper's shipment. It partitions by both `shipper_id` and `shipment_id`
so that identical shipment IDs belonging to different shippers do not
collide. Greenleaf reporting should filter this shared view to `SHP04`.

## Freshness observations

An earlier BigQuery freshness check returned approximately **2 seconds
behind**. This was a point-in-time observation, not proof of sustained
compliance with Greenleaf's 60-second freshness target.

A later operational investigation on **15 December 2026** examined the
Greenleaf OCEAN stream:

- 174 SHP04 OCEAN events were observed in the preceding 10 minutes.
- The latest observed event age was approximately 9 seconds.
- The P95 event age was approximately 560 seconds.
- Kafka consumer lag was 4.

These measurements show that events were flowing, but the P95 observation
does not demonstrate that the 60-second target was being met.

Event age and end-to-end processing latency are different measurements.
Event age indicates how old an event is when observed. To demonstrate the
customer's freshness target accurately, the platform should measure the
time from platform receipt to BigQuery availability, using reliable
receipt and availability timestamps.

The existing monitoring included an AIR Pub/Sub alert, but a dedicated
freshness alert for Greenleaf's OCEAN Kafka path was still outstanding
at the time of the investigation.

## Improvement for the launch customer

For Greenleaf Foods (SHP04), I would:

1. Measure end-to-end freshness from platform receipt to BigQuery
   availability.
2. Monitor the percentage of events available within 60 seconds,
   alongside average and P95 latency.
3. Configure a dedicated alert for the OCEAN ingestion path when
   freshness approaches or exceeds the target.
4. Investigate Kafka lag, Dataflow processing delays, and BigQuery
   write delays separately so that the source of a delay can be identified.

The earlier two-second observation is useful historical evidence, but
sustained compliance with the 60-second target still needs to be
demonstrated.
