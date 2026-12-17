# Multi-tenant freight platform — redesigned architecture

**Status:** Proposed target architecture for 25 shippers. Documentation only; not deployed.

## 1. Architecture diagram

```mermaid
flowchart TB
    subgraph CUSTOMERS["25 CUSTOMER TENANTS"]
        O["Ocean events"]
        A["Air events and launch traffic"]
        R["Rail CSV — weekly SFTP"]
        S["Customer users and APIs"]
        SENSOR["Greenleaf container sensors"]
        ERP["Vertex ERP"]
    end

    subgraph INGEST["INGESTION AND ACCESS"]
        AUTH["Tenant authentication"]
        API["API gateway — quotas and rate limits"]
        STREAM["Managed event ingestion"]
        FILES["Secure SFTP and file ingestion"]
    end

    subgraph PROCESS["PROCESSING"]
        ROUTE["Tenant-aware validation and routing"]
        LIVE["Streaming processing and deduplication"]
        BATCH["Scheduled batch processing"]
        ALERT["Rules and notification processing"]
        PREDICT["Arrival prediction and confidence"]
        BENCH["Privacy-safe daily benchmarks"]
    end
    subgraph DATA["DATA PLATFORM"]
        RAW["Tenant-separated raw archive"]
        CURATED["Curated shipment and reliability data"]
        SENSORDB["Greenleaf sensor data — 1 year"]
        AUDIT["Immutable scorecards and audit history"]
        MART["Tenant-scoped analytical views"]
        DELETE["Tenant data inventory and deletion"]
    end

    subgraph SERVICES["CUSTOMER SERVICES"]
        STATUS["Shipment status API"]
        REL["Carrier reliability API"]
        DASH["Customer dashboards"]
        NOTIFY["Customer-specific alerts"]
        EXPORT["Scheduled customer exports"]
        PREDVIEW["Predictions and scorecards"]
        MARKET["Aggregated lane benchmarks"]
    end
    subgraph OPERATIONS["SECURITY AND OPERATIONS"]
        IAM["Tenant IAM and data access policies"]
        OBS["Monitoring, SLOs and cost attribution"]
        CI["Pull requests and CI/CD"]
        TF["Remote Terraform state and environments"]
        DR["Multi-zone resilience and regional recovery"]
        RUN["Runbooks and shared on-call"]
    end

    O --> STREAM
    A --> STREAM
    R --> FILES
    ERP --> FILES
    SENSOR --> STREAM
    S --> AUTH --> API

    STREAM --> ROUTE
    FILES --> ROUTE
    ROUTE --> LIVE
    ROUTE --> BATCH
    LIVE --> RAW
    BATCH --> RAW
    LIVE --> CURATED
    BATCH --> CURATED
    LIVE --> SENSORDB
    LIVE --> ALERT
    CURATED --> PREDICT
    CURATED --> BENCH
    CURATED --> MART
    PREDICT --> AUDIT
    BENCH --> MART

    API --> STATUS
    API --> REL
    MART --> STATUS
    MART --> REL
    MART --> DASH
    ALERT --> NOTIFY
    PREDICT --> PREDVIEW
    AUDIT --> PREDVIEW
    CURATED --> EXPORT
    MART --> MARKET

    RAW --> DELETE
    CURATED --> DELETE
    SENSORDB --> DELETE
    AUDIT --> DELETE

    IAM -.-> ROUTE
    IAM -.-> DATA
    IAM -.-> API
    OBS -.-> PROCESS
    OBS -.-> SERVICES
    CI --> PROCESS
    CI --> SERVICES
    TF --> DR
    DR -.-> DATA
    RUN --> OBS
    O --> STREAM
    A --> STREAM
    R --> FILES
    ERP --> FILES
    SENSOR --> STREAM
    S --> AUTH --> API

    STREAM --> ROUTE
    FILES --> ROUTE
    ROUTE --> LIVE
    ROUTE --> BATCH
    LIVE --> RAW
    BATCH --> RAW
    LIVE --> CURATED
    BATCH --> CURATED
    LIVE --> SENSORDB
    LIVE --> ALERT
    CURATED --> PREDICT
    CURATED --> BENCH
    CURATED --> MART
    PREDICT --> AUDIT
    BENCH --> MART

    API --> STATUS
    API --> REL
    MART --> STATUS
    MART --> REL
    MART --> DASH
    ALERT --> NOTIFY
    PREDICT --> PREDVIEW
    AUDIT --> PREDVIEW
    CURATED --> EXPORT
    MART --> MARKET

    RAW --> DELETE
    CURATED --> DELETE
    SENSORDB --> DELETE
    AUDIT --> DELETE
    IAM -.-> ROUTE
    IAM -.-> DATA
    IAM -.-> API
    OBS -.-> PROCESS
    OBS -.-> SERVICES
    CI --> PROCESS
    CI --> SERVICES
    TF --> DR
    DR -.-> DATA
    RUN --> OBS

```

## 2. Greenleaf Foods (SHP04) — customer-specific requirements

- Refrigerated containers send a sensor reading every minute while at sea.
- An out-of-safe-range reading must reach the destination warehouse within 60 seconds.
- Retain Greenleaf sensor readings for one year.
- If a vessel carrying Greenleaf containers is expected to arrive more than 12 hours late, notify the destination warehouse team within five minutes.
- Notifications must go only to the relevant destination warehouse team.

## 3. Shared platform requirements

Although Greenleaf remains the launch customer, the redesigned platform must be capable of supporting 25 independent shippers.

- Enforce strict tenant isolation across ingestion, storage, APIs, dashboards and exports.
- Support verified deletion of a departing tenant's data within 30 days.
- Keep shared platform costs within the $50 average monthly target per shipper at 25 shippers.
- Target 99.5% monthly availability, multi-zone resilience and regional recovery with RPO no greater than one hour.
- Use separate development, test and production environments, remote Terraform state, pull-request reviews, CI/CD and shared runbooks.
- Publish lane benchmarks only when privacy protections prevent disclosure of individual shippers.

## 4. Decisions requiring validation

1. Choose the tenant data-isolation model.
2. Select managed services after cost and workload testing.
3. Validate multi-zone availability and regional recovery.
4. Confirm benchmark privacy and suppression rules.
5. Calculate costs at 25 shippers and the incremental cost of the 26th.
6. Define the recovery-time objective and backup-expiry rules.
