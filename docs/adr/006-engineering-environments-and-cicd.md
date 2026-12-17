# ADR 006: Engineering environments and CI/CD

- **Status:** Proposed
- **Date:** 2026-12-18

## Context

The Session 11 evolution brief introduces five engineers who
must work independently without making uncontrolled production
changes.

The platform needs separate development, test and production
environments. Infrastructure changes must be reviewed through
pull requests and applied through an automated pipeline.

Terraform state must not remain in one engineer's Cloud Shell.
Any engineer taking on-call responsibility must be able to
follow shared operational runbooks.

## Options considered

1. Allow engineers to make direct changes in shared environments.
2. Use separate environments with manual deployment approval.
3. Use separate environments, centrally managed Terraform state,
   pull-request reviews and automated CI/CD.

## Decision

Adopt the third approach as the proposed engineering operating
model.

- Maintain separate development, test and production environments.
- Store Terraform state in a centrally managed remote backend
  with access control, state locking and versioning where supported.
- Never rely on an individual engineer's Cloud Shell for
  authoritative Terraform state.
- Require pull requests and peer review for production changes.
- Run automated validation, tests and deployment pipelines.
- Restrict production permissions to approved deployment identities.
- Maintain shared runbooks for deployment, rollback, incidents,
  recovery and routine operations.
- Ensure all five engineers can access the documentation and
  follow the on-call procedures.

## Consequences

### Benefits

- Reduces manual production changes and configuration drift.
- Supports collaboration and independent development.
- Makes infrastructure changes reviewable and traceable.
- Improves consistency of deployments and on-call handovers.

### Costs and risks

- Separate environments increase resource and administration costs.
  Non-production resources should be scaled down when not in use
  to protect the monthly platform budget.
- CI/CD pipelines and remote state require initial setup and
  ongoing maintenance.
- Incorrect permissions or pipeline configuration can still
  introduce production risk.
- Pipeline failures may delay changes until corrected.

## Validation

Before production approval:

1. Verify environment separation and access permissions.
2. Test remote Terraform state access, locking and recovery.
3. Confirm production changes require an approved pull request
   and pipeline.
4. Test deployment rollback.
5. Have each engineer follow the runbooks in a simulated
   operational exercise.
