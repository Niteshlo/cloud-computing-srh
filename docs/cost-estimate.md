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
