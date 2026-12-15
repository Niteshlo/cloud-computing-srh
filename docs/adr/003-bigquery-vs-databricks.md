# ADR 003: BigQuery vs Databricks for Analytics

## Status
Accepted

Date: 2026-12-15

## Context

Greenleaf Foods (SHP04) needs shipment analytics, carrier reliability reporting and access to operational data. The platform uses Google Cloud services, and BigQuery is already integrated with the event-processing and batch-data workflows.

Session 9 also explored a Databricks lakehouse using exported event data and carrier-reliability results. This was a separate analytical exercise, not a replacement of the production-oriented BigQuery workflow.

## Options considered

1. **BigQuery:** A serverless analytics warehouse integrated with Google Cloud Storage, Pub/Sub and Dataflow. It supports SQL analytics without managing a database cluster, but costs depend on storage and query usage.

2. **Databricks:** A lakehouse platform supporting Delta tables, notebooks, data engineering and machine learning. It provides flexible data-processing and ML capabilities, but introduces another platform, data movement and additional operational or usage costs.

## Decision

Retain BigQuery as the primary analytics warehouse for the freight platform. It is already used by the batch and event-processing workflows and provides a central location for shipment status and carrier-reliability reporting.

Use Databricks as a complementary lakehouse and machine-learning evaluation environment, as demonstrated in Session 9. The exercise does not mean that the production event pipeline or BigQuery reporting has migrated to Databricks.

## Consequences

- BigQuery remains the main destination for platform analytics and operational reporting.
- Existing Google Cloud ingestion and processing workflows can continue to write to BigQuery.
- Databricks provides a separate environment for Delta Lake, time-travel and machine-learning experiments.
- Exporting data to Databricks introduces data movement and requires care to keep analytical datasets consistent.
- Running both platforms in production could increase cost and complexity, so Databricks should be adopted beyond experimentation only when its additional capabilities justify that overhead.
