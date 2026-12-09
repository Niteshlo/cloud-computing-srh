# Week 3: Freight Data Platform – Lambda, Kappa and Lakehouse

## 1. Lambda and Kappa architectures

### Lambda architecture (Batch)

- Uses Google Cloud Storage (GCS) to store raw freight events.
- Uses Spark on Dataproc to process historical data.
- Writes carrier reliability results into BigQuery.
- Suitable for historical analysis and periodic reporting.

### Kappa architecture (Streaming)

- Uses Kafka to receive live freight events.
- Uses Dataflow to process streaming events.
- Writes results into BigQuery.
- Supports continuous processing and fresher information.

Both architectures were implemented and tested. They use the same reliability SQL logic, although their processing pipelines are different.

## 2. Yesterday's batch versus streaming comparison

The BigQuery tables were:

- `freight.carrier_reliability_batch`
- `freight.carrier_reliability_stream`

The comparison showed:

- November 30 and December 3 results matched.
- December 4 showed differences for all six carriers.
- The batch table had more arrived shipments than the replay table.

On December 4, the differences were:

| Carrier | Batch arrivals | Replay arrivals |
|---|---:|---:|
| ATL | 74 | 73 |
| BLC | 67 | 66 |
| HRZ | 86 | 83 |
| KST | 69 | 68 |
| NWL | 82 | 80 |
| ORS | 75 | 73 |

Investigation found 10 valid arrival events in Kafka and the GCS archive that were missing from `replay_events`. The exact cause was not established.

The comparison showed why data completeness and reliability checks are important.

## 3. What Databricks Gold adds

In Session 9, I used Databricks Free Edition to build a lakehouse using Delta tables.

The three stages were:

- Bronze: stores the raw events.
- Silver: filters invalid records and removes duplicate event IDs.
- Gold: calculates carrier reliability using the same SQL logic.

The Gold table provides a refined and reusable reliability dataset.

I also used Delta Lake time travel to inspect table history and restore an earlier version after an intentional overwrite.

This demonstrates the benefits of Delta transaction logs compared with ordinary Parquet files.

## 4. Machine learning experiment

I trained two Logistic Regression models using MLflow.

| Metric | Lane only | Lane + carrier |
|---|---:|---:|
| Test accuracy | 53.4% | 71.5% |
| Balanced accuracy | 53.8% | 71.6% |
| Always-on-time baseline | 53.8% | 53.8% |

Adding carrier information improved test accuracy by 18.1 percentage points.

The second model is more useful for a shipper choosing between carriers before booking. An operations team monitoring shipments already in transit would need additional live shipment information.

## 5. Lakehouse versus BigQuery for Greenleaf Foods

BigQuery is suitable for Greenleaf's reporting requirements because it provides managed SQL analytics and integrates with the existing Google Cloud pipelines.

A Databricks lakehouse provides additional capabilities:

- Bronze, Silver and Gold data refinement.
- Delta Lake transactions and time travel.
- Machine learning experiments using MLflow.
- A unified environment for data engineering and machine learning.

For Greenleaf, I would keep BigQuery as the main reporting platform because the existing freight architecture already uses it.

Databricks could complement BigQuery for advanced data preparation, historical analysis and predictive modelling.

The lakehouse does not need to replace the existing platform to provide value.
