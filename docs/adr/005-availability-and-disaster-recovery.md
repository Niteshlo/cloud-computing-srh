# ADR 005: Availability and disaster recovery

- **Status:** Proposed
- **Date:** 2026-12-18

## Context

The Session 11 evolution brief requires the freight platform's
operations view to be available 99.5% of each month. A failure
of one availability zone must not make the entire platform
unavailable.

If the complete region is lost, the platform must recover with
a recovery point objective (RPO) of no more than one hour.
The proposed recovery time objective (RTO) is no more than four hours. This is a planning target and must be validated through recovery exercises.

The existing coursework environment used a single-zone GKE
cluster. It does not demonstrate the required production
availability or regional disaster recovery.

## Options considered

1. Keep the existing single-zone design.
2. Distribute critical workloads across multiple zones in the
   primary region.
3. Add a cross-region recovery design with replicated or
   recoverable data and documented restoration procedures.

## Decision

Adopt a proposed multi-zone architecture for critical services
and a documented cross-region disaster recovery capability.

- Distribute critical compute workloads across availability
  zones where the selected service supports it.
- Identify single points of failure in ingestion, processing,
  storage, APIs and monitoring.
- Define backup, replication and restoration requirements for
  each critical data store.
- Design recovery procedures to achieve an RPO of no more
  than one hour after regional loss.
- Target an RTO of no more than four hours after regional loss.
  Validate this target through timed recovery exercises.
- Monitor availability against the 99.5% monthly target. For a
30-day month, this permits approximately 3 hours and 36 minutes
of downtime; the customer-facing operations view must remain
below the four-hour monthly downtime limit.

## Consequences

### Benefits

- Reduces dependence on one availability zone.
- Aims to keep critical Greenleaf temperature-alert processing
  available during a single-zone failure; failover must be tested.
- Provides a documented approach to regional recovery.
- Makes recovery objectives measurable and testable.

### Costs and risks

- Multi-zone capacity and cross-region replication increase cost.
- Replication does not replace tested backups.
- Recovery depends on service quotas, configuration,
  credentials and data availability in the recovery region.
- The $1,250 monthly target for 25 shippers may constrain
  the level of redundancy that can be afforded.

## Validation

Before production approval:

1. Test critical service operation during a simulated zone failure.
2. Demonstrate regional recovery with measured RPO and RTO.
3. Verify backup restoration and data consistency.
4. Measure the additional cost of multi-zone and cross-region
   resources.
5. Confirm that availability monitoring measures the customer-
   facing operations view.
