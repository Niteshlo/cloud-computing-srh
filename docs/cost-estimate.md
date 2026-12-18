# Cost estimate

Launch customer: Greenleaf Foods (customer budget $100/month)

## What you've spent so far

Billing period: **16 November–15 December 2026**.
Project: `cc-nitesh`. Grouped by service, showing usage cost before savings.

| Service | Gross usage | Savings | Net cost | What it was |
|---|---:|---:|---:|---|
| Compute Engine | €18.05 | €0.00 | €18.05 | GKE nodes and compute workloads |
| Kubernetes Engine | €43.15 | -€43.15 | €0.00 | GKE usage before savings |
| Cloud Storage | €1.38 | €0.00 | €1.38 | Raw events, staging and storage |
| Cloud Monitoring | €1.22 | €0.00 | €1.22 | Metrics, dashboard and alerting |
| Cloud Dataflow | €1.21 | €0.00 | €1.21 | Streaming and batch processing |
| Networking | €4.65 | -€4.65 | €0.00 | Network traffic and related resources |
| BigQuery | €0.01 | €0.00 | €0.01 | Analytical storage and queries |
| Cloud Pub/Sub | €0.00 | €0.00 | €0.00 | Event messaging |
| Dataproc | €0.00 | €0.00 | €0.00 | No reported usage cost |
| App Engine | €0.00 | €0.00 | €0.00 | No reported usage cost |
| **Total** | **€69.67** | **-€47.80** | **€21.87** | |

The net cost is after the reported savings and before any additional credits. The separate GCP billing budget is configured in EUR (€100/month); it is a cloud-account alerting control, not Greenleaf's contractual USD budget.
Kubernetes Engine and Networking usage were fully offset by savings.

## Always-on cost scenario: Kafka/GKE course implementation

Estimated cost for an average month (730 hours) in `europe-west3`, if the Kafka/GKE course implementation and Dataflow streaming worker run continuously.

This is an infrastructure scenario, not a final forecast for a redesigned Pub/Sub-based production architecture.

| Part of your platform | What runs | Per month |
|---|---|---:|
| GKE compute | One `e2-standard-4` node for 730 hours | $126.05 |
| Persistent disks | 30 GiB GKE boot disk + 3 x 10 GiB Kafka disks (`pd-balanced`) | $7.20 |
| Dataflow streaming | One `e2-standard-2` worker, 730 hours, default 400 GB disk | $137.28 |
| **Baseline subtotal** | | **$270.53** |

Assumptions:
- GKE is a zonal cluster. The estimate assumes the $74.40 monthly GKE free-tier credit is available in full to cover the estimated $73.00 monthly cluster management fee (730 hours x $0.10). The credit is shared across the Cloud Billing account; if it is used by other clusters, additional management charges may apply. Node compute and disks are still charged.
- Dataflow uses one worker because the launcher sets both minimum and maximum workers to 1. It does not configure Streaming Engine or a smaller disk.
- The baseline prices are illustrative planning assumptions in USD, not a current pricing quote.
- For comparison with the separate EUR-denominated GCP billing control (not the customer's USD target), the baseline is converted using the ECB reference rate on 15 December 2026: €1 = $1.0733. This gives approximately **€252.05 per month**.
- This is a baseline, not a complete invoice forecast. Pub/Sub, BigQuery, Cloud Storage, networking, logging and monitoring can add usage-based charges. App Engine costs depend on traffic and scaling.

## Against the budget

- Baseline estimate: **$270.53 per month**, or **$170.53 over** Greenleaf's **$100 monthly budget**. Variable service charges are additional. The EUR conversion is included only to help compare the estimate with the GCP billing budget.
- Dataflow is the largest estimated component because the streaming worker is assumed to run continuously, with its compute resources and default persistent disk.
- First cost-saving option: review whether Dataflow must run continuously or whether a lower-cost processing design can still meet Greenleaf's 60-second freshness target. Reducing or stopping the worker would reduce cost but could delay shipment updates.
- A single GKE node is a cost-conscious baseline, not a highly available production design. Reducing its size or removing Kafka storage could affect capacity or event durability.
- The actual workshop spend of €21.87 is historical usage, not the cost of operating the platform continuously.

## Session 11: multi-tenant cost model

### Cost target at 25 shippers

Greenleaf's monthly budget is $100. The Session 11 requirement sets
the average platform cost per shipper at no more than half that amount.

- Maximum average cost: $50 per shipper per month.
- Maximum total platform cost at 25 shippers: $1,250 per month.

The $1,250 figure is a spending ceiling, not a measured forecast.

### Shared and tenant-specific costs

Separate the monthly bill into:

- Shared costs: baseline compute, networking, monitoring, security,
  backups and platform operations.
- Tenant-specific costs: ingestion, processing, storage, queries,
  exports, notifications and customer-specific workloads.

At 25 shippers, the cost test is:

Shared monthly cost + all 25 tenant-specific costs <= $1,250.

For an initial equal-allocation view, divide shared costs by 25.
Attribute tenant-specific costs to the tenant that caused them.
Review actual usage so that heavy users do not hide their costs
inside the shared allocation.

### Incremental cost of the 26th shipper

The incremental monthly bill for shipper 26 is:

26th shipper's additional usage cost
+ any additional shared capacity required.

If existing shared capacity has room, the incremental cost may
mainly be ingestion, processing, storage, queries and exports.
If a capacity threshold is reached, include the extra infrastructure.

A reliable dollar estimate requires measured workload assumptions
and current service prices. It must not be inferred from the
historical €21.87 bill or the illustrative $249.15 course setup.
The 26th-shipper amount remains to be measured before approval.

### Cost controls and validation

- Apply per-tenant usage quotas and query limits.
- Schedule or batch workloads when customer freshness requirements allow.
- Keep cold historical data in lower-cost storage where appropriate.
- Track shared and tenant-specific costs separately.
- Load-test at four times the current event volume.
- Validate the monthly total against the $1,250 ceiling at 25 shippers.
- Measure the 26th shipper's incremental bill and check for capacity steps.


### Session 11 workload assumptions

The following figures are planning assumptions, not measured production
traffic or a final pricing quote.

- Historical project replay baseline: approximately 12,570 events
  per day. This is the coursework baseline, not a measured total
  across 25 shippers.
- Growth assumption: four times the historical project baseline
  for initial redesigned-platform capacity planning.
- Planned baseline workload: approximately 50,280 events per day.
  This is a planning scenario, not a validated 25-shipper forecast.
- Average event size: 1 KB (1,000 bytes, decimal), assumed for cost modelling.
- Planning month: 30 days.
- Estimated monthly events: approximately 1.508 million.
- Estimated published event data: approximately 1.508 GB per month.
- Assuming one subscription delivery, combined publish and delivery
  throughput is approximately 3.02 GB per month.

Pub/Sub may remain within the first 10 GiB monthly free throughput
allowance, subject to total usage across the billing account and
additional subscriptions. This is a provisional $0 estimate, not
a guaranteed account charge.

### Dataflow streaming — 25-shipper planning estimate

Planning assumption: one continuously running Dataflow streaming job
for 730 hours per month in europe-west3.

For a separate 25-shipper capacity-planning scenario, use one default
streaming worker resource profile without Streaming Engine. This is a
larger planning scenario, not the `e2-standard-2` worker configured by
the Session 07 launcher:

| Resource | Assumption | Monthly estimate |
|---|---|---:|
| Worker vCPU | 4 vCPU x $0.069 x 730 hours | $201.48 |
| Worker memory | 15 GiB x $0.003557 x 730 hours | $38.95 |
| Persistent disk | 400 GB x $0.000054 x 730 hours | $15.77 |
| **Dataflow baseline** | **One worker, 730 hours** | **$256.20** |

These are planning estimates using published Dataflow rates, not
measured charges or a final quote. The estimate excludes additional
workers, Streaming Engine, logging, networking and other dependent
services. Autoscaling above one worker increases the compute cost;
persistent disk billing depends on the configured maximum worker count.

This baseline shows that a continuously running default Dataflow
worker is expensive relative to the platform's $1,250 monthly ceiling.
The design must validate worker sizing, autoscaling limits and
alternative processing patterns before production approval.


### BigQuery — 25-shipper planning estimate

The platform workload assumption is approximately 1.508 million
events per month, with an average event message size of 1 KB.

For a conservative storage illustration only, assume each event
also occupies 1 KB of BigQuery logical storage. This is a planning
proxy, not a measured BigQuery row size: the stored representation
may be smaller or larger than the Pub/Sub message.

| Component | Planning assumption | Monthly estimate |
|---|---|---:|
| New event data | Approximately 1.508 GB per month | Accumulates over time |
| Twelve-month event data | Approximately 18.1 GB (16.9 GiB), before other data | Illustrative storage level |
| On-demand queries | Within the first 1 TiB processed per month | $0 provisionally |

BigQuery's first 10 GiB of storage and first 1 TiB of on-demand
query processing are free each month, subject to billing-account
usage. At the end of this illustrative twelve-month period, the
event data alone would exceed the 10 GiB storage allowance by
approximately 6.9 GiB. At the indicative Frankfurt active logical
storage rate of $0.023 per GiB-month, the excess represents an
estimated storage run-rate of approximately $0.16 per month at
that point. This is not the cumulative storage cost for the year.

This illustration excludes Greenleaf's separate sensor dataset,
additional audit history, benchmark workloads, query usage above
the free allowance and other tenants' retained data. Actual costs
depend on measured BigQuery logical bytes, retention, queries and
total billing-account usage.

Use partition filters, clustered tables and maximum-bytes-billed
query limits to control analytical costs.

### Cloud Storage — 25-shipper planning estimate

The raw event archive and customer-specific retained data must be
costed separately. The historical Cloud Storage charge of €1.38
does not establish the future archive size or monthly storage cost.

For Greenleaf sensor retention, use this explicitly provisional
sizing scenario:

- Active refrigerated containers: 100 (planning assumption only).
- Reading frequency: one reading per container per minute.
- Average reading size: 1 KB (planning assumption).
- Daily readings: 144,000.
- Daily sensor data: approximately 144 MB.
- Monthly sensor data: approximately 4.32 GB for a 30-day month.
- One-year retained sensor data: approximately 52.56 GB for 365 days.

These figures exclude file-format overhead, metadata, replication,
versioning, backups and other storage operations.

The final Cloud Storage estimate must use the selected storage
class and location, actual object and operation counts, retention
policy and any replication or backup requirements. The 100-container
scenario must be replaced with Greenleaf's confirmed container count
before production approval.

#### Greenleaf sensor storage cost illustration

Assume Cloud Storage Standard regional storage in europe-west3
at an indicative published rate of $0.023 per GiB-month.

The 52.56 GB steady-state sensor archive is approximately
48.95 GiB. Its estimated storage charge is:

48.95 GiB x $0.023 = approximately $1.13 per month.

This is storage capacity only. It excludes object operations,
replication, backups, network transfer and metadata overhead.
The container count and reading size remain planning assumptions.

### Shared services — costs still to validate

The following shared services are required by the proposed architecture.
Their monthly costs are not yet quantified and must not be treated as zero.

| Shared service | Cost driver | Estimate status |
|---|---|---|
| Cloud Monitoring and Logging | Metrics volume, log ingestion and retention | To measure |
| Networking | Inter-zone traffic, internet egress and regional replication | To measure |
| Identity and security | IAM, audit logging, secrets and security controls | To validate |
| API hosting | Requests, compute, scaling and gateway charges | To measure |
| Notifications | Message delivery and processing volume | To measure |
| Backups and disaster recovery | Backup storage, replication and recovery capacity | To measure |
| Raw event archive | Event volume, retention, object operations and storage class | To measure |

The historical Cloud Monitoring charge of €1.22 is evidence of
course-project usage only; it is not a production estimate for
25 shippers.

The final cost model must include these services before claiming
that the $1,250 monthly ceiling is met.

### Cost allocation at 25 shippers — partial estimate

The following allocation separates quantified costs from services
that still require measurement. It is not a final platform forecast.

| Cost item | Monthly platform cost | Allocation |
|---|---:|---|
| Dataflow streaming baseline | $256.20 | Shared equally: $10.25 per shipper |
| Greenleaf sensor storage | $1.13 | SHP04 only |
| Pub/Sub | $0 provisionally | Shared; subject to free allowance |
| BigQuery | $0 initially provisionally | Shared; storage grows over time |
| Other shared services and raw archive | Not yet measured | To be measured and allocated |

The quantified partial platform subtotal is approximately $257.33
per month. This excludes unpriced services and is not evidence that
the $1,250 monthly platform ceiling has been met.

The partial average is approximately $10.29 per shipper per month
when the Greenleaf-specific sensor storage is included in the
platform total and divided across 25 shippers. This is an allocation
average, not an assertion that every shipper incurs the same cost.

### 26th shipper — incremental cost method

The 26th shipper must be costed using its incremental workload,
not by dividing the existing platform bill by 26.

Incremental monthly cost is:

- Tenant-specific ingestion, storage, queries and exports for the
  additional shipper.
- Additional shared processing and service usage caused by that
  shipper.
- Any additional worker, disk, capacity or availability step needed
  to maintain service targets.

The current estimate does not contain enough measured information
to assign a reliable dollar amount to the 26th shipper. Measure its
incremental workload and check whether existing shared capacity can
absorb it before assigning a final figure.

### 26th shipper — illustrative workload scenario

For an average-tenant illustration, divide the projected baseline
platform workload equally across 25 shippers to estimate the
additional workload of one hypothetical 26th shipper. This is
not a forecast for Greenleaf or any other named customer. Actual
tenant traffic and customer-specific workloads will differ.

| Measure | Existing 25 shippers | Average additional shipper |
|---|---:|---:|
| Events per day | 50,280 | Approximately 2,011 |
| Events per 30-day month | 1,508,400 | 60,336 |
| Event data per month at 1 KB | 1.508 GB | Approximately 60.3 MB |
| Pub/Sub publish plus one delivery | 3.02 GB | Approximately 120.7 MB |

The additional shipper's event traffic is provisionally expected
to fit within the Pub/Sub free allowance, subject to total
billing-account usage and subscription deliveries.

Using the 1 KB BigQuery storage proxy, the additional shipper
adds approximately 60.3 MB of logical event data per month.
This is a planning estimate, not measured storage.

If the existing Dataflow worker has sufficient spare capacity,
the 26th shipper may not require another fixed worker. If capacity
testing requires one additional identical worker, the illustrative
incremental Dataflow cost is $256.20 per month. This is a
conditional capacity-step scenario, not an assumed automatic charge.

The 26th shipper's final incremental bill must also include its
measured raw archive, queries, exports, notifications and any
additional shared services. These costs remain unquantified.

### Side-by-side platform cost scenarios

The following comparison uses only the quantified partial estimate.
It is not a complete production bill because several shared
services and tenant-specific costs remain unmeasured.

| Measure | 25 shippers | 26 shippers: no new worker | 26 shippers: one additional worker |
|---|---:|---:|---:|
| Dataflow streaming workers | 1 | 1 | 2 |
| Dataflow monthly estimate | $256.20 | $256.20 | $512.40 |
| Greenleaf sensor storage illustration | $1.13 | $1.13 | $1.13 |
| Quantified partial platform total | $257.33 | $257.33 | $513.53 |
| Partial average per shipper | $10.29 | $9.90 | $19.75 |
| Remaining amount below the 25-shipper reference ceiling (not a 26-shipper budget) | $992.67 | $992.67 | $736.47 |

The 26-shipper averages are allocation illustrations: they divide
the quantified platform subtotal by 26. The Greenleaf sensor
storage remains attributable to SHP04; it is not an equal
individual cost for every shipper.

The no-new-worker scenario assumes the existing worker has enough
spare capacity to process the additional workload while meeting
freshness and availability targets. This must be demonstrated by
load and resilience testing.

The additional-worker scenario assumes one more worker with the
same illustrative configuration and monthly rate as the first.
It is a capacity-step example, not a confirmed requirement.

The $1,250 comparison ceiling is the Session 11 target for
25 shippers. The 26-shipper figures are shown to explain marginal
capacity and allocation; they do not establish a new approved
budget for 26 shippers.

Neither scenario is a final platform forecast. Raw archive,
monitoring and logging, networking, API hosting, security,
backups, disaster recovery, queries, exports and notifications
still need measured or quoted costs before budget compliance
can be confirmed.
