# ADR 004: Multi-tenant data isolation

- **Status:** Proposed
- **Date:** 2026-12-17

## Context

The freight platform was initially designed for Greenleaf Foods (SHP04).
The Session 11 evolution brief requires the platform to support 25
independent shippers while preserving strict customer data isolation.

A shipper must never access another shipper's shipment events, rates,
carrier results, sensor readings, dashboards, API responses or exports.
A departing shipper's data must be located and deleted within 30 days
when contract terms and applicable retention rules permit.

## Options considered

1. **Separate projects per shipper:** provides strong resource
   and access boundaries, but increases infrastructure and
   administration overhead as the platform grows.
2. **Separate BigQuery datasets per shipper:** provides clear
   analytical data boundaries, but increases dataset and policy
   management effort.
3. **Shared tables with enforced row-level policies:** reduces
   duplication and simplifies shared analytics, but requires
   rigorous authorization and isolation testing.

## Decision

Adopt tenant-aware data isolation as a mandatory platform-wide design.

- Assign every shipper a unique tenant ID.
- Derive tenant identity from authenticated credentials, not an
  untrusted tenant ID supplied by the customer.
- Enforce authorization in APIs and processing services.
- Apply tenant-level access policies to analytical data.
- Separate and restrict raw Cloud Storage objects by tenant.
- Include tenant identity in logs, exports and data inventories.
- Test cross-tenant access denial before production release.

The initial implementation should evaluate separate BigQuery datasets
against shared tables with enforced row-level policies. The final choice
requires security and cost testing; this ADR does not claim that either
model has already been deployed.

## Consequences

### Benefits

- Reduces the risk of one shipper seeing another shipper's information.
- Supports customer-specific APIs, dashboards and exports.
- Makes tenant-level cost attribution and deletion easier.
- Preserves Greenleaf as the launch customer while allowing expansion.

### Costs and risks

- Tenant identity must be propagated correctly through every pipeline.
- Access policies and deletion workflows increase operational complexity.
- Shared tables require careful policy testing.
- Separate datasets may increase administration and operating costs.

### Cost and freshness impact

The additional monthly cost of tenant isolation is not yet measured.
It must be included in the 25-shipper cost model. Authorization and
tenant filtering must not prevent Greenleaf's unsafe-temperature
alerts from reaching the warehouse within 60 seconds. The alert path
must be isolated from competing tenant workloads, and a tenant
authorization failure must fail closed without silently dropping or
misrouting a Greenleaf safety alert. Alert delivery and routing must
be monitored and tested independently.

## Deletion and retention

Maintain an inventory of each tenant's raw, curated, exported and
replicated data. A deletion workflow must verify the removal of data
within 30 days, including applicable backups and derived datasets.

Retention obligations must be resolved explicitly. For example,
Greenleaf sensor readings require one-year retention, while other
customers may have different contractual or legal requirements.
Any exception to deletion must be documented and approved.

## Validation

Before production approval:

1. Test that one tenant cannot query or retrieve another tenant's data.
2. Test API, dashboard, raw-object and export authorization.
3. Test deletion across raw, curated, replicated and derived data.
4. Verify that audit records capture access and deletion activity.
5. Measure the cost and operational effort of the selected isolation model.

