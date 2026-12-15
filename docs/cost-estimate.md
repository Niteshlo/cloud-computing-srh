# Cost estimate

Launch customer: Greenleaf Foods (budget $100 per month)

## What you've spent so far

Billing period: **16 November–15 December 2026**. Project: `cc-Nitesh`. Grouped by service, using **Usage cost** (before savings).

| Service | Spent so far | What it was |
|---|---:|---|
| Compute Engine | €17.97 | GKE nodes and compute workloads |
| Kubernetes Engine | €41.60 | GKE usage before savings |
| Cloud Storage | €1.38 | Raw events, Dataflow staging and storage |
| Cloud Monitoring | €1.22 | Monitoring metrics, dashboard and alerting |
| Cloud Dataflow | €1.21 | Streaming and batch data processing |
| Networking | €4.49 | Network traffic and related resources |
| BigQuery | €0.01 | Analytical storage and queries |
| Cloud Pub/Sub | €0.00 | Event messaging |
| Dataproc | €0.00 | No reported Dataproc usage cost |
| App Engine | €0.00 | No reported App Engine usage cost |
| **Total** | **€67.88** | **Usage cost before savings** |

The Billing report showed a subtotal of **€21.80 after savings**, before credits. The production estimate below is separate from this historical workshop spend.

## Always-on cost scenario: Kafka/GKE course implementation

Estimated cost for a 30-day month (730 hours) in `europe-west3`, if the Kafka/GKE course implementation and Dataflow streaming worker run continuously. This is an infrastructure scenario, not a final forecast for a redesigned Pub/Sub-based production architecture.

| Part of your platform | What runs | Per month |
|---|---|---:|
| GKE compute | One `e2-standard-4` node for 730 hours | $116.14 |
| Persistent disks | 30 GB GKE boot disk + 30 GB Kafka disks (`pd-balanced`) | $6.54 |
| Dataflow streaming | One `e2-standard-2` worker, 730 hours, default 400 GB disk | $126.47 |
| **Baseline subtotal** | | **$249.15** |

Assumptions:
- GKE is a zonal cluster. The estimate assumes its cluster management fee is covered by the applicable GKE free-tier credit; node compute and disks are still charged.
- Dataflow uses one worker because the launcher sets both minimum and maximum workers to 1. It does not configure Streaming Engine or a smaller disk.
- These figures are illustrative planning assumptions shown in USD to match Greenleaf's project budget. They have not been independently validated as current USD prices.
- This is a baseline, not a complete invoice forecast. Pub/Sub, BigQuery, Cloud Storage, networking, logging and monitoring can add usage-based charges. App Engine costs depend on traffic and scaling.


## Against the budget

- Baseline subtotal: **$249.15 per month**, at least **$149.15 over** the $100 monthly budget. Variable service charges are additional.
- Dataflow is the largest estimated component because the streaming worker is assumed to run continuously, with its compute resources and default persistent disk.
- First cost-saving option: review whether Dataflow must run continuously or whether a lower-cost processing design can still meet Greenleaf's 60-second freshness target. Reducing or stopping the worker would reduce cost but could delay shipment updates.
- A single GKE node is a cost-conscious baseline, not a highly available production design. Reducing its size or removing Kafka storage could affect capacity or event durability.


