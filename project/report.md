# Greenleaf Foods (SHP04) — Project Report

## 1. Architecture and why

I designed the freight analytics platform for Greenleaf Foods, a shipper moving packaged food by ocean. Because the goods have a limited shelf life, operations teams need timely shipment updates to adjust warehouse receiving schedules, capacity and stock planning. Executives also need carrier reliability and cost information.

Greenleaf's main targets are:
- Shipment-event freshness of 60 seconds.
- At least 65% on-time arrivals on every trade lane.
- A monthly platform budget of $100.

I selected a Lambda architecture because the platform has two different data needs. Operations need current shipment events, while executives need historical analysis from scheduled carrier data.

**Live path:** The implemented Dataflow pipeline reads ocean events from Kafka and air events from the Pub/Sub subscription, combines the live inputs, and processes them for BigQuery reporting. Greenleaf is ocean-only, so its course implementation uses the Kafka ocean-event path. The 60-second freshness objective is a service target, not a result assumed to have been achieved.

**Batch path:** Scheduled carrier files are stored in Google Cloud Storage and loaded into BigQuery. SQL transformations produce curated reliability and performance tables for executive reporting.

BigQuery provides a shared analytical store for both paths. This avoids requiring operational users and executives to work with separate reporting systems.

The course also used Kafka on GKE, Spark on Dataproc and Databricks to explore alternative event-processing and analytical approaches. These components should not all be assumed to run continuously in a future Greenleaf production design.

## 2. Service choices and trade-offs

**Kafka for the implemented Greenleaf ocean-event path; Pub/Sub for the air-event path.** The Dataflow code reads ocean events from Kafka and air events from Pub/Sub. Since Greenleaf ships by ocean only, Kafka is the implemented input for its course pipeline. Kafka supports partitioned event streams and replay, but requires operating brokers and persistent storage on GKE. Pub/Sub is managed and reduces broker operations, but the current code uses it for the separate air-event input. A future redesign could evaluate moving Greenleaf's ocean ingestion to Pub/Sub to reduce operational overhead, subject to replay, ordering and freshness requirements.

**Lambda rather than Kappa.** Lambda separates low-latency event processing from scheduled batch processing. This fits Greenleaf's combination of live shipment tracking and scheduled carrier files. Kappa could simplify processing by converting all inputs into events and using one streaming path, but would require additional work to ingest and replay historical files consistently. The trade-off is that Lambda can duplicate transformation logic and requires monitoring of two paths.

**BigQuery rather than Databricks as the primary reporting store.** BigQuery integrates with the Google Cloud ingestion services and supports SQL-based analytical reporting without requiring a continuously running Spark cluster. Databricks was used to explore Delta Lake, time travel and machine-learning workflows. It is valuable for advanced lakehouse and ML workloads, but keeping it as an additional production dependency would increase platform complexity and cost. BigQuery is therefore the primary reporting store in this design.

The platform uses Dataflow for managed stream processing and SQL transformations for analytical tables. Spark on Dataproc was explored for batch and replay analysis, but a Dataproc cluster is not required to remain running in the course implementation or the future Greenleaf design.

## 3. What I tried, what failed, and what I changed

I built the platform incrementally through the course sessions, starting with Google Cloud storage and BigQuery, then adding GKE and Kafka, Pub/Sub and App Engine, Dataflow, Spark and Databricks. I also added production-readiness controls using Terraform and GitHub Actions.

One important data-quality issue appeared during the reliability analysis. Counting journeys by `shipment_id` alone could combine separate journeys for the same shipment identifier. I corrected the journey key to include carrier, shipment, origin and destination. This made the reliability calculation distinguish separate journeys correctly.

During the streaming replay work, I also compared the number of raw Kafka events with the valid, distinct events written to BigQuery. The difference showed why parsing, validation and deduplication must be considered when reconciling event counts. Raw event totals should not automatically be treated as valid shipment-event totals.

For production readiness, I configured a Cloud Monitoring alert for the age of unacknowledged messages on the `air-events-dataflow` subscription, with a one-minute threshold and email notification. I also configured a monthly budget and billing notifications. GitHub Actions checks Terraform formatting and validation and runs the Python tests. The workflow is green on the main branch.

These changes improved data quality and operational visibility. They do not, by themselves, prove that every Greenleaf service-level target has been met; freshness, reliability and cost must still be evaluated against measured results.

## 4. Meeting the targets: freshness, reliability and budget

### Freshness

Greenleaf's freshness target is 60 seconds. In the implemented course pipeline, Dataflow reads Greenleaf's ocean events from Kafka and writes processed events for BigQuery reporting. The one-minute Cloud Monitoring alert I configured watches the separate `air-events-dataflow` Pub/Sub subscription. It is useful for the platform's air-event path, but it does not monitor Greenleaf's Kafka ocean-event input.

The 60-second target has therefore not yet been demonstrated by that alert. Greenleaf needs monitoring of Kafka consumer lag and end-to-end ocean-event freshness. I would measure event-to-BigQuery age using the BigQuery availability timestamp minus the source event timestamp, and separately measure processing latency using the BigQuery availability timestamp minus the platform-received timestamp. Both should be monitored so that delayed source events can be distinguished from slow platform processing.

### Reliability

I analysed October 2026 historical bookings for Greenleaf. On-time means that actual arrival is no more than 24 hours after scheduled arrival.

| Lane | Shipments | On-time | Target |
|---|---:|---:|---:|
| GBFXT → CNSHA | 29 | 79.3% | 65% |
| CNSHA → NLRTM | 31 | 54.8% | 65% |
| NLRTM → USHOU | 30 | 56.7% | 65% |
| CNYTN → USLAX | 24 | 45.8% | 65% |

Three of the four lanes are below the target. CNYTN → USLAX is the weakest lane, at 45.8%, which is 19.2 percentage points below the target. The results are based on 114 historical shipments, so they provide a baseline rather than a guarantee of future performance.

The platform can help Greenleaf identify delays earlier and analyse carrier performance, but it cannot directly control vessel schedules or guarantee that carriers achieve the 65% target.

### Budget

The monthly budget is $100. The billing report for 16 November to 15 December 2026 showed €67.88 in usage cost before savings and a subtotal of €21.80 after savings, before credits. This is historical workshop spend, not a forecast of the production platform's monthly cost.

The always-on Kafka/GKE course-infrastructure scenario is estimated at $249.15 per month. It assumes one continuously running `e2-standard-4` GKE node, 30 GB of GKE boot disk and Kafka persistent disks, and one continuously running `e2-standard-2` Dataflow worker using its default 400 GB disk. This scenario is $149.15 above the $100 budget, before additional variable costs such as Pub/Sub, BigQuery, storage, networking and monitoring. It is not a final forecast for a redesigned Pub/Sub-based production architecture.

This always-on course-infrastructure scenario therefore does not meet the budget target. The first cost-saving investigation would be whether the continuously running Dataflow worker and the GKE/Kafka resources are necessary for the production design. Reducing or removing them could lower costs, but may affect event-processing freshness, replay capability or durability. Any change must be tested against Greenleaf's 60-second freshness requirement.

## 5. The redesign

*To be completed after the architecture board and evolution brief.*
