# Greenleaf Foods (SHP04) — Proposed Data Architecture

## 1. Customer context and objectives

Greenleaf Foods (SHP04) imports and exports packaged food with limited
shelf life. When an ocean vessel is delayed, warehouse teams need
shipment information quickly so they can adjust receiving schedules,
warehouse capacity and stock planning.

This architecture focuses exclusively on ocean shipments.

The customer requirements are:

| Requirement | Target |
|---|---|
| Shipment mode | Ocean only |
| Data freshness | 60 seconds |
| On-time reliability | At least 65% on every trade lane |
| Monthly budget | $100 |
| Processing approach | Lambda architecture |

The four trade lanes are:

| Origin | Destination | Trade lane |
|---|---|---|
| GBFXT | CNSHA | North Europe–Asia |
| CNSHA | NLRTM | Asia–North Europe |
| NLRTM | USHOU | Transatlantic |
| CNYTN | USLAX | Transpacific |

On-time performance means that actual arrival is no more than
24 hours after scheduled arrival.

## 2. Architecture pattern: Lambda

Greenleaf receives two types of data:

- Live ocean shipment tracking events.
- Scheduled carrier files used for historical analysis and reporting.

These sources have different processing and freshness requirements.
The proposed Lambda architecture therefore has two paths:

- A live path for operational shipment visibility.
- A batch path for historical carrier and lane performance analysis.

## 3. Architecture diagram

```mermaid
flowchart TB
    subgraph LIVE["LIVE PATH — 60-second freshness target"]
        A["Ocean carrier tracking events"]
        B["Pub/Sub"]
        C["Dataflow streaming"]
        D["Event-time processing, validation and deduplication"]
        E["BigQuery live shipment tables"]
        F["Operations dashboard"]
        G["Delay detection and notification capability"]
        H["Warehouse team"]

        A --> B --> C --> D --> E
        E --> F
        E --> G --> H
    end

    subgraph BATCH["BATCH PATH — scheduled processing"]
        J["Daily carrier files"]
        K["Cloud Storage raw zone"]
        L["BigQuery load jobs and SQL transformations"]
        M["BigQuery curated tables"]
        N["Executive performance reports"]

        J --> K --> L --> M --> N
    end

    E -. "Historical analysis" .-> M
```

## 4. Live processing path

1. Ocean carriers provide shipment tracking events such as departures,
   arrivals and delay updates.
2. Pub/Sub receives the incoming events.
3. Dataflow processes the events continuously.
4. Event-time processing handles late and out-of-order events.
   Validation and deduplication help maintain data quality.
5. BigQuery live tables make processed shipment information available
   for operational queries.
6. An operations dashboard can present current shipment status.
7. Delay detection can identify shipments at risk of exceeding the
   24-hour arrival-delay threshold.
8. Notifications can help warehouse teams prepare and re-plan.

**Freshness target:** Processed shipment information should become
available in BigQuery within 60 seconds of event receipt.

This is a target that must be measured and tested end to end. It is
not a claim that the target has already been achieved.

## 5. Batch processing path

1. Carriers provide scheduled files containing shipment and performance
   information.
2. Cloud Storage retains the original files in a raw-data zone.
3. BigQuery load jobs and SQL transformations process the files.
4. BigQuery curated tables hold cleaned historical information.
5. Executive reports can show carrier reliability, average delay and
   performance by trade lane.

The batch path supports historical analysis. It is not intended to
meet the 60-second live freshness target.

## 6. Reliability measurement

The reliability target is at least 65% on time for each of the four
trade lanes.

On-time shipments are those whose actual arrival is no more than
24 hours after scheduled arrival.

The historical baseline from the analysis of 114 SHP04 shipments was:

| Trade lane | Shipments | On-time | Average delay |
|---|---:|---:|---:|
| GBFXT → CNSHA | 29 | 79.3% | 38.5 hours |
| CNSHA → NLRTM | 31 | 54.8% | 33.5 hours |
| NLRTM → USHOU | 30 | 56.7% | 48.4 hours |
| CNYTN → USLAX | 24 | 45.8% | 47.3 hours |

Three of the four lanes were below the 65% target in this historical
baseline. CNYTN → USLAX had the weakest on-time performance, while
NLRTM → USHOU had the highest average delay.

The platform provides visibility and evidence to support operational
decisions. It cannot independently guarantee carrier or vessel
arrival performance.

## 7. Cost and operational considerations

The approved monthly budget is **$100**.

The design prioritizes managed services and controlled processing
volumes:

- Pub/Sub for incoming live events.
- Dataflow for streaming processing.
- Cloud Storage for raw carrier files.
- BigQuery for live and historical analytical tables.
- BigQuery load jobs and SQL for scheduled batch processing.

The cost estimate must account for ingestion, streaming compute,
storage, queries, logging, monitoring and data transfer where
applicable.

Actual costs must be validated using the Google Cloud pricing
calculator and observed billing data. The $100 budget is a spending
limit, not a requirement to spend the full amount.

Budget alerts, monitoring and sensible resource limits should be
configured to reduce the risk of unexpected costs.

## 8. Limitations and trade-offs

- Lambda requires two processing paths that must be maintained.
- Late, duplicate and out-of-order events require careful handling.
- Business logic and monitoring may be duplicated across the paths.
- Scheduled batch processing does not provide immediate updates.
- Dashboards and notification delivery must be implemented and
  verified before they can be described as operational.
- End-to-end freshness must be measured under realistic workloads.
- Historical reliability results do not guarantee future performance.
- The system can detect and communicate delays, but cannot guarantee
  vessel arrivals or achieve the 65% reliability target by itself.

## 9. Relationship to the course implementation

The course exercises have explored additional technologies and
processing approaches, including Kafka on GKE, Dataflow replay,
Dataproc/Spark and Databricks.

These exercises demonstrate alternative technologies and analytical
workflows. They are not all mandatory always-running components of
the proposed Greenleaf production architecture.

The production design should use the simplest service combination
that satisfies Greenleaf's freshness, reliability, analytical and
budget requirements.
