## 13. Deployment and Teardown Runbook

This runbook explains how to deploy and safely stop the Freight Data Platform.

### 13.1 Prerequisites

- Google Cloud project: `cc-nitesh`.
- Region: `europe-west3`.
- GKE zone: `europe-west3-a`.
- Configure each Terraform session's `terraform.tfvars` using its example file.
- Activate the Python virtual environment when running Dataflow.

### 13.2 Deployment order

| Order | Session | Main actions |
|---|---|---|
| 1 | Session 1 | Apply Terraform for foundational resources and raw storage. |
| 2 | Session 2 | Apply Terraform for BigQuery and run `./load.sh`. |
| 3 | Session 4 | Apply Terraform for GKE and Artifact Registry; build and deploy the generator. |
| 4 | Session 5 | Restore GKE nodes if needed, install Strimzi and apply Kafka manifests. |
| 5 | Session 6 | Apply Terraform for messaging resources; create App Engine and deploy from `app`. |
| 6 | Session 7 | Apply Terraform, configure the Kafka VPC listener and launch Dataflow. |
| 7 | Session 8 | Apply Terraform, create the temporary Dataproc cluster, run batch and replay jobs, then delete the cluster. |
| 8 | Session 9 | Export files and follow the separate Databricks workshop. |
| 9 | Session 10 | Apply Terraform for monitoring, dashboard and budget; verify CI on `main`. |

Terraform-managed sessions normally start with:

```bash
terraform init
terraform plan
terraform apply
```

### 13.3 Teardown and cost control

1. **Dataflow:** Drain active streaming jobs before stopping the pipeline. Verify:
   ```bash
   gcloud dataflow jobs list --region europe-west3 --status=active
   ```

2. Dataproc: Delete the temporary Spark cluster after batch processing:

```
gcloud dataproc clusters delete freight-spark --region europe-west3 --quiet
```

A `NOT_FOUND` response means the cluster is already absent.

3. GKE: Scale the node pool to zero:

```
cd ~/cloud-computing-srh/sessions/04-docker-and-kubernetes-on-gke/starter
terraform apply -var node_count=0
```

This stops worker VMs while retaining the cluster and persistent data.

4. Applications: Stop local generators and producer processes. App Engine can scale down when idle.

5. Verify: Check remaining compute resources:

```
gcloud dataflow jobs list --region europe-west3 --status=active
gcloud dataproc clusters list --region europe-west3
kubectl get nodes
```

Data-retention warning: Do not run `terraform destroy`, delete the Kafka namespace or delete its PersistentVolumeClaims during routine shutdown. Kafka's persistent disks retain event data required for replay and analysis. Storage charges may continue even when the GKE node pool is at zero.

Keep the raw archive, BigQuery datasets and tables, and Session 10 monitoring resources unless there is an explicit decision to remove them.

### 13.4 Operational references

* Session 1 – GCP foundations
* Session 2 – Data storage
* Session 4 – GKE
* Session 5 – Kafka
* Session 6 – Pub/Sub and App Engine
* Session 7 – Dataflow
* Session 8 – Spark and Dataproc
* Session 10 – Production readiness

