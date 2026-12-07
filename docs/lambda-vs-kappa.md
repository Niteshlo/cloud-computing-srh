# Lambda vs Kappa: Carrier Reliability

## Objective

Build the daily carrier reliability table in two ways:

- **Lambda:** Spark batch processing on Dataproc, reading the raw GCS archive.
- **Kappa:** replaying Kafka events through the Dataflow pipeline and building the table in BigQuery.

Both paths use the same reliability logic from `reliability.sql`.

## Comparison

| Question | Lambda: Spark batch | Kappa: Kafka replay |
|---|---|---|
| Runtime to rebuild | Not formally measured | Not formally measured |
| Cost to run | Not formally measured | Not formally measured |
| Code to maintain | Spark job and shared SQL | Dataflow pipeline, BigQuery build script and shared SQL |
| Correctness | Built from the raw archive | December 4 comparison shows missing arrival records |

## Correctness findings

The batch and stream tables matched for November 30 and December 3.

For December 4, the stream table contained fewer arrivals than the batch table for all six carriers.

Further investigation found:

- Ten December 4 arrival events were present in Kafka.
- The same ten events were present in the GCS raw archive.
- All ten passed the Dataflow parser's required-field and event-type validation when checked independently.
- Those ten event IDs were absent from BigQuery's `freight.replay_events` table.
- The exact reason for their absence has not been established.

The comparison therefore shows a data discrepancy in the replay path. It does not prove the exact failure point.

## Recommendation

For monthly executive carrier-reliability reporting, I would currently choose the Lambda batch path. It produces the more complete result in this comparison because the December 4 replay output is missing valid arrival events.

The Kappa path remains useful for fresher operational reporting, but I would investigate and validate the replay discrepancy before relying on it for this report.

## Limitations

Runtime and cost were not recorded as controlled measurements, so no numerical performance or cost comparison is claimed.

The workshop tables contain shared multi-shipper data; this comparison is not limited to Greenleaf Foods (SHP04).
