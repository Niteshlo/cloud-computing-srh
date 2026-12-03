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

The `freight.live_status` view provides the latest event for each shipment.

## Freshness result

The BigQuery freshness query returned **2 seconds behind**.

Greenleaf's freshness target is 60 seconds. The observed result is therefore
within the target.

The Dataflow monitoring graphs showed data freshness and system latency
remaining close to zero after the initial startup spikes.

## Improvement for the launch customer

I would keep monitoring data freshness and system latency and configure
alerts if freshness approaches the 60-second target. This would help the
team detect delays in the streaming pipeline early and respond before
shipment visibility is affected.
