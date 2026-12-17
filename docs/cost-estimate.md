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

Estimated cost for a 30-day month (730 hours) in `europe-west3`, if the Kafka/GKE course implementation and Dataflow streaming worker run continuously.

This is an infrastructure scenario, not a final forecast for a redesigned Pub/Sub-based production architecture.

| Part of your platform | What runs | Per month |
|---|---|---:|
| GKE compute | One `e2-standard-4` node for 730 hours | $116.14 |
| Persistent disks | 30 GB GKE boot disk + 30 GB Kafka disks (`pd-balanced`) | $6.54 |
| Dataflow streaming | One `e2-standard-2` worker, 730 hours, default 400 GB disk | $126.47 |
| **Baseline subtotal** | | **$249.15** |

Assumptions:
- GKE is a zonal cluster. The estimate assumes its cluster management fee is covered by the applicable GKE free-tier credit; node compute and disks are still charged.
- Dataflow uses one worker because the launcher sets both minimum and maximum workers to 1. It does not configure Streaming Engine or a smaller disk.
- The baseline prices are illustrative planning assumptions in USD, not a current pricing quote.
- For comparison with the separate EUR-denominated GCP billing control (not the customer's USD target), the baseline is converted using the ECB reference rate on 15 December 2026: €1 = $1.0733. This gives approximately **€232.13 per month**.
- This is a baseline, not a complete invoice forecast. Pub/Sub, BigQuery, Cloud Storage, networking, logging and monitoring can add usage-based charges. App Engine costs depend on traffic and scaling.

## Against the budget

- Baseline estimate: **$249.15 per month**, or **$149.15 over** Greenleaf's **$100 monthly budget**. Variable service charges are additional. The EUR conversion is included only to help compare the estimate with the GCP billing budget.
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

