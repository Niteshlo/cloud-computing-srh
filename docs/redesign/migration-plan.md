# Migration plan

From today's platform to the redesign, without losing data.

## Phases

| Phase | What changes | What keeps running meanwhile | How you know it worked | How you'd undo it |
|---|---|---|---|---|
| 1. Foundation and preparation | Establish development, test/staging and production environments. Move Terraform state to a protected remote GCS backend with versioning and controlled access. Introduce tenant identity, tenant-aware data access, IAM policies, audit logging, CI/CD and monitoring. Design multi-zone deployment and cross-region recovery. | The existing Greenleaf ingestion, Dataflow, BigQuery and dashboard path remains unchanged. Existing customer data and raw archives are not modified. | Terraform plans and CI checks pass. Access tests prove that one tenant cannot read another tenant's data. Remote state recovery is tested. Security, backup and recovery procedures are documented. | Revert infrastructure and application changes through reviewed PRs. Keep the existing environment and state available until the new foundation is verified. Do not delete the original state or resources. |
| 2. Build and migrate data | Deploy tenant-aware processing and storage in parallel. Add automated onboarding and deletion workflows, per-tenant cost attribution and quotas. Implement Greenleaf sensor alerts and vessel-delay notifications. Add the required interfaces for other shipper capabilities as prioritized. Backfill historical data into the redesigned tables. | The existing Greenleaf service remains the source of customer-facing results. New pipelines run in parallel and are initially validated without replacing existing outputs. | Compare old and new event counts by tenant, lane, event type and time period. Reconcile shipment totals and reliability metrics. Test isolation, freshness, sensor alert latency, notification routing, retention and deletion. Load-test approximately four times today's event volume and test uneven tenant traffic. | Stop the new pipeline and return reads and notifications to the old path. Retain the original raw data and processing configuration. Correct the migration and replay the affected data before trying again. |
| 3. Gradual onboarding and cutover | Move Greenleaf first after acceptance, then onboard additional shippers in controlled batches. Enable tenant-specific configurations, API access and scheduled exports as each customer passes testing. Retire obsolete components only after all dependent workloads have moved. | During each cutover, the old path remains available for rollback. Unmigrated shippers continue using their existing approved path. Avoid sending duplicate customer notifications during parallel operation. | Each tenant passes access-isolation and functional tests. Compare live freshness, on-time metrics, notification delivery, API latency, availability and actual cost. Confirm the platform-wide average is no more than $50 per shipper per month across 25 shippers. | Route the affected tenant back to the old path, disable the new tenant configuration and investigate. Keep the old environment until the rollback window has passed and customer acceptance is recorded. |

## Greenleaf migration: primary project path

Greenleaf Foods (SHP04) is the first migration and acceptance
reference because it is the customer implemented in this project.
The existing ocean Kafka, Dataflow and BigQuery path, together
with the air-event pipeline and reliability analysis, provides
the baseline for comparison.

Before cutover, validate Greenleaf event and shipment counts,
event-time ranges, shipment status, carrier reliability results
and end-to-end freshness. Test the redesigned path against the
customer-specific requirements: refrigerated-container readings
every minute, delivery of an out-of-safe-range alert to the
warehouse within 60 seconds, one-year sensor-data retention, and
a notification to the destination warehouse within five minutes
when a vessel is expected to arrive more than 12 hours late.

Keep the existing Greenleaf path available until these checks,
tenant-isolation tests, recovery tests and customer acceptance
pass. Other shippers are future onboarding scenarios; their
integrations must not be represented as completed migrations in
this project.

## Routine onboarding: shipper 25

Shipper 25 should use the same automated onboarding workflow as
every other tenant. It must not require manual production changes.

### Onboarding procedure

1. Confirm the customer contract, shipper identifier, retention
   requirements, data sources, contacts and service requirements.
2. Create a tenant configuration file containing the tenant ID,
   approved source mappings, required data products, retention
   policy and quota settings. Store secrets separately in an
   approved secret manager.
3. Submit the configuration through a pull request. Review it
   and run automated validation.
4. Run the infrastructure and application pipeline to provision
   tenant-specific access, ingestion, storage policies, API
   permissions, monitoring and cost attribution.
5. Test with sample data. Verify that SHP25 can access its own
   records but cannot access another tenant's data.
6. Validate ingestion, shipment status, carrier reliability,
   retention, quotas, alerts and monitoring.
7. Obtain acceptance, enable the tenant through the approved
   deployment pipeline and record the evidence.

### Illustrative commands

These commands describe the proposed workflow. They are examples,
not scripts or GitHub workflows already implemented in this repo.

    ./scripts/validate-tenant.sh tenants/SHP25.yaml
    terraform plan -var-file=tenants/SHP25.tfvars
    gh workflow run tenant-onboarding.yml -f tenant_id=SHP25

The Terraform plan must be reviewed through a pull request.
Production changes must be applied by the approved CI/CD pipeline,
not by a manual production apply from Cloud Shell.

### Expected duration

Planning target: complete routine onboarding within one working
day after the contract, credentials, source mappings and customer
requirements are ready.

This is a proposed target, not a measured result. Complex source
integrations, data backfills, security reviews or customer-specific
testing may take longer. Record actual elapsed time and blockers.

### Acceptance criteria

- Tenant identity and permissions are configured and tested.
- Cross-tenant access tests pass.
- Ingestion and required APIs return the expected tenant data.
- Retention, quotas, monitoring and cost attribution are active.
- Customer acceptance and deployment evidence are recorded.
- Rollback can disable the new tenant without affecting others.

## The data

- **What moves, and how:** Preserve the existing raw archive as the migration source. Rebuild historical analytical tables from tenant-tagged Cloud Storage files where possible. Replay retained Kafka or Pub/Sub events where appropriate and available. Use controlled backfills with recorded time ranges and tenant identifiers. Do not assume that every course exercise pipeline is a production source.

- **How you check nothing was lost:** Compare source and destination counts by tenant, event type, lane and event-time period. Compare distinct shipment and event IDs, duplicate counts, null or invalid records, and key business totals. Reconcile carrier reliability results and shipment status totals. Investigate every unexplained difference before cutover. Record migration counts and validation results.

- **How you avoid duplicate processing:** Use stable event IDs and idempotent writes. Record backfill checkpoints and replay ranges. During parallel operation, prevent duplicate notifications and customer exports by using controlled routing and delivery identifiers.

- **What you delete, and when:** Do not delete original data during migration. After a valid tenant deletion request, start a tracked workflow and complete deletion from active storage, BigQuery tables, derived data, exports, replicas and caches within 30 days. Maintain an inventory of copies and record deletion evidence. Backups must have a documented maximum retention period and scheduled expiry; where individual deletion from an immutable backup is not possible, isolate the backup from normal use, prevent restoration of deleted tenant data into production, and expire the backup within the documented 30-day deadline. If a legal or contractual retention obligation prevents deletion, document the specific data, reason, access restrictions and approved retention deadline, and explain the exception rather than claiming deletion is complete. Verify that other tenants' data remains intact.

- **How retention works:** Apply tenant-specific retention policies. Greenleaf sensor readings must remain available for one year. Other customer retention requirements must be configured separately. Helix Pharma's seven-year audit and lineage requirement must not be shortened by a general lifecycle policy.

## Cost while you migrate

Running old and new systems side by side temporarily increases costs. The existing illustrative always-on Kafka/GKE and Dataflow scenario is approximately $270.53 per month (approximately €252.05) before variable charges; it is not a measured cost for the redesigned platform. The historical bill and this illustrative scenario must not be treated as interchangeable.

Use measured billing data to calculate the migration cost:

- **Old monthly run rate:** measure the existing services that remain active.
- **New monthly run rate:** measure the redesigned services at the expected migration workload.
- **Dual-running monthly cost:** old run rate plus new run rate plus additional transfer, backfill and validation costs.
- **Temporary migration cost:** dual-running monthly cost multiplied by the actual overlap period, adjusted for one-off migration charges.

Initial planning assumption: limit full dual-running to two weeks, with a formal review before extending it. Migrate in stages so that only the workloads needed for validation run twice. Stop obsolete resources only after acceptance and rollback approval.

The steady-state target is an average platform cost of no more than $50 per shipper per month across 25 shippers, or $1,250 per month in total. The 26th shipper's incremental monthly cost must be calculated from measured variable costs and any additional capacity step; it must not be assumed to be zero.
