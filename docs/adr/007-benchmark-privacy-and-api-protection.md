# ADR 007: Benchmark privacy and API tenant protection

- **Status:** Proposed
- **Date:** 2026-12-18

## Context

The Session 11 brief requires daily carrier performance benchmarks
across shippers sharing the same shipping lane.

A shipper must not be able to identify another shipper's
shipments, carrier arrangements or operational performance.

Sparse lanes may contain only one or two shippers. Publishing
statistics for these lanes could expose commercially sensitive
information.

The platform API must provide authenticated shipment status and
carrier reliability information. One shipper's heavy API usage
must not slow down other shippers.

## Options considered

1. Publish unrestricted lane-level data and allow unrestricted
   API requests.
2. Publish privacy-controlled aggregate benchmarks and enforce
   tenant-specific API access and usage limits.
3. Avoid cross-tenant benchmarks and provide only individual
   shipper statistics.

## Decision

Adopt the second approach as the proposed design.

### Benchmark privacy

- Calculate daily carrier performance using aggregated lane data.
- Require contributions from at least five distinct shippers
  before publishing a benchmark. This is a proposed minimum
  cohort threshold and must be validated through privacy review.
- Suppress results for lanes that do not meet the threshold.
- Do not expose individual shipments, shipper identities or
  identifiable carrier arrangements.
- Review small sample sizes, repeated queries and changes
  between reporting periods for potential inference risks.
- Publish benchmarks only after privacy and data-quality checks.

### API tenant protection

- Authenticate every API request.
- Derive tenant identity from trusted credentials, not from
  an unrestricted tenant ID supplied by the caller.
- Enforce tenant scope on every shipment and carrier reliability
  query.
- Apply per-tenant quotas, rate limits and query budgets.
- Monitor request volume, latency and resource consumption
  by tenant.
- Use pagination, caching or asynchronous processing where
  appropriate to protect shared services.
- Audit access and rejected cross-tenant requests.

## Consequences

### Benefits

- Supports useful cross-shipper market benchmarks while
  reducing disclosure risk.
- Prevents access to another shipper's operational records.
- Helps prevent one tenant from consuming disproportionate
  shared API capacity.
- Protects Greenleaf's time-critical temperature-alert path
  from competing benchmark and API workloads. Benchmark and API
  processing must not cause unsafe-temperature alerts to exceed
  the 60-second delivery target.
- Provides measurable controls for privacy and service fairness.

### Costs and risks

- Sparse lanes may have no publishable benchmark.
- Cohort size alone does not guarantee anonymity.
- Rate limits and query budgets require monitoring and tuning.
- Additional isolation, monitoring and aggregation controls
  increase operating complexity and cost.

## Validation

Before production approval:

1. Test that a shipper cannot access another tenant's API data.
2. Verify that benchmarks are suppressed below the proposed
   five-shipper threshold.
3. Conduct privacy testing for inference through repeated
   queries and changing aggregates.
4. Load-test a heavy tenant and measure its effect on other
   tenants' API latency.
5. Verify per-tenant quotas, rate limits, audit records and
   monitoring.
