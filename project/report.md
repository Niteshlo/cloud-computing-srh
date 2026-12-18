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

Greenleaf's target is for shipment events to become available in BigQuery within 60 seconds. The implemented Dataflow pipeline reads Greenleaf ocean events from Kafka and writes processed events for BigQuery reporting. The configured Cloud Monitoring alert watches the separate `air-events-dataflow` Pub/Sub subscription; it does not monitor Greenleaf's Kafka ocean-event path.

During a live investigation on 15 December 2026, 174 SHP04 ocean events were observed in the preceding 10 minutes. The latest event was approximately 9 seconds old, but the P95 event age was approximately 560 seconds. A Kafka consumer-lag snapshot showed 4 messages across the three partitions. These observations confirm that events were flowing, but do not demonstrate that the 60-second target was met. Event age is also not the same as end-to-end processing latency.

A production implementation should record source event time, platform receive time and BigQuery availability time. It should measure event-to-BigQuery age and processing latency separately, and alert on Kafka consumer lag and freshness for the ocean path.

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

The monthly platform budget is $100. The billing report for 16 November to 15 December 2026 showed €69.67 in gross usage, €47.80 in savings and a net subtotal of €21.87 before additional credits. This is historical workshop spend, not a forecast of the cost of continuously operating the production platform.

The always-on Kafka/GKE course-infrastructure scenario is estimated at $270.53 per month (approximately €252.05 using the exchange-rate assumption documented in `docs/cost-estimate.md`). This is $170.53 above Greenleaf's $100 monthly budget, before additional variable costs. It assumes a continuously running GKE node, persistent disks and a continuously running Dataflow worker. It is an illustrative planning scenario, not a current pricing quote or a forecast for the redesigned architecture.

The course infrastructure therefore exceeds Greenleaf's $100 monthly budget by approximately $170.53 if left running continuously. The separate €100 GCP billing budget is a cloud-account monitoring control, not the shipper's target. GKE worker nodes, Dataflow jobs and Dataproc clusters were stopped or scaled to zero after testing. A production design must validate its actual costs under realistic traffic and retain budget alerts before deployment.

## 5. The redesign

For a production redesign, I would first evaluate replacing the self-managed Kafka-on-GKE ocean ingestion path with managed Pub/Sub. This could reduce broker, node and persistent-disk operations. Before switching, I would test ordering, replay, retention and delivery behaviour against Greenleaf's requirements. Kafka should only be retained if its replay or streaming characteristics provide sufficient value to justify its operating cost.

I would keep Cloud Storage as the raw-file and event archive, Dataflow for managed stream processing where required, and BigQuery as the reporting store. The pipeline should validate required fields, preserve event identifiers, handle duplicates idempotently and make late or invalid events visible for investigation. Historical carrier files would continue through a batch path with shared, tested reliability definitions.

Operational monitoring should cover the complete ocean path: source-to-BigQuery freshness, processing latency, consumer or subscription backlog, failed records and pipeline availability. Alerts should be based on Greenleaf's 60-second objective rather than relying on the existing air-event alert.

Finally, I would right-size or autoscale processing resources based on measured traffic, avoid leaving development clusters running, and test the design against Greenleaf's $100 monthly budget. Any cost reduction must be validated against freshness, replay and durability. The historical lane results should also drive carrier reviews, especially for CNYTN → USLAX, while recognising that the platform can identify performance problems but cannot control vessel schedules.

### Multi-tenant evolution

The next stage is to evolve the Greenleaf platform into a shared
service for up to 25 independent shippers. Each shipper must have
a unique tenant identity. Authentication and authorization must
prevent access to another shipper's events, rates, reports,
dashboards, API responses and exports.

Onboarding should use a repeatable, automated process rather than
manual infrastructure changes. When a contract ends and deletion
is requested, a tenant inventory and deletion workflow must cover
raw files, analytical data, derived results, exports, replicas and
applicable backups within 30 days. Retention obligations, such as
Greenleaf's one-year sensor retention, must be handled explicitly.

The redesigned service should target 99.5% monthly availability,
with less than four hours of downtime per month. At 99.5% availability,
a 30-day month permits at most 3 hours and 36 minutes of downtime.
Multi-zone deployment should protect against a single-zone failure.
Regional disaster recovery must achieve an RPO of no more than one
hour and a proposed RTO of no more than four hours. Both are planning
targets that must be validated through timed recovery exercises.

The engineering team should use separate development, test and
production environments. Terraform state should be stored remotely
with controlled access. Infrastructure and application changes
should pass through pull requests and automated pipelines, supported
by monitoring, runbooks and audit records.

For Greenleaf, the platform must process refrigerated-container
sensor readings every minute while at sea and retain those readings
for one year. Unsafe readings must reach the warehouse within
60 seconds. If a vessel is expected to arrive more than 12 hours
late, only the relevant destination warehouse team must be notified
within five minutes.

The platform-wide cost target is an average of no more than $50
per shipper per month at 25 shippers, giving a maximum total
platform cost of $1,250 per month. This is a target derived from
Greenleaf's $100 budget, not a measured forecast. Shared and
tenant-specific costs must be measured separately, including the
incremental cost of onboarding a 26th shipper.

Migration should proceed in phases: establish security and
infrastructure foundations, introduce tenant-aware processing,
validate data and isolation, then onboard customers gradually.
The existing Greenleaf path should remain available as a rollback
option until the replacement passes functional, performance,
security and cost checks.


### Riskiest migration step and rollback

The riskiest step is switching Greenleaf's live event ingestion
from the existing Kafka-based path to the redesigned managed
ingestion path. An incomplete cutover could lose or delay events,
create duplicate processing, or prevent temperature alerts from
reaching the warehouse within 60 seconds.

I would reduce this risk by running the new path in parallel
without initially replacing the existing customer-facing path.
Before cutover, I would reconcile event and shipment IDs, counts,
event-time ranges, shipment status and reliability results. I would
also test duplicate handling, alert latency, notification routing
and recovery under representative load.

The cutover would be stopped and rolled back if reconciliation
shows unexplained missing events, tenant-isolation tests fail,
the Greenleaf freshness or alert targets are missed, or the new
path causes incorrect customer-facing results. I would route
Greenleaf back to the existing path, disable the new route and
preserve the raw source data. Affected events would be replayed
using stable event IDs and idempotent writes before another
cutover attempt. The old path would not be retired until the new
path passes acceptance checks.

The main trade-off is temporary duplicate infrastructure and
validation cost. I would keep the overlap controlled and measure
it against the migration budget rather than risk an unverified
production switch.

### Benchmarking and API protection

Carrier benchmarks should use daily lane-level aggregates across
eligible shippers. A minimum cohort of five shippers per lane is
a proposed privacy threshold, not a guarantee of anonymity.
Suppress results for sparse lanes where individual activity could
be inferred. Review the threshold before release.

The authenticated API should derive tenant identity from credentials,
not a customer-supplied tenant ID. Apply per-tenant quotas, rate
limits and workload controls so that one shipper's usage does not
degrade service for others.

### Extending the Greenleaf platform to other shippers

Greenleaf Foods (SHP04) remains the primary implementation and
the reference customer for this project. The proposed multi-tenant
architecture should make it possible to onboard other shippers
without changing Greenleaf's pipeline or weakening its
temperature-alert requirements.

Other customers introduce additional configuration needs:
Alpine Outdoor (SHP01) requires rail SFTP ingestion and a lower
cost target; Nordic Home (SHP02) needs daily arrival predictions
and reproducible scorecards; Brightwave (SHP03) needs temporary
air-traffic scaling and restricted pre-launch access; Vertex
(SHP05) needs at-risk shipment reporting and nightly ERP exports;
Coastline (SHP06) needs hourly dashboards and long-term cold
storage; and Helix Pharma (SHP07) needs seven-year audit retention
and a formal delay-acknowledgement process.

These are future platform capabilities, not additional customer
implementations completed in this project. They should be
introduced through tenant-specific configuration, acceptance
tests and cost validation. Greenleaf's existing data, reliability
analysis and safety-critical service requirements remain the
baseline for validating the redesign.
