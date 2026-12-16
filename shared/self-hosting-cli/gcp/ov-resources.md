| Resource | Notes |
| --- | --- |
| Compute Engine instances | One for Single Node; master nodes and a managed instance group of media nodes for Elastic and High Availability |
| A static address and a firewall rule | The ports OpenVidu needs |
| A passthrough TCP load balancer | High Availability only |
| A Cloud Storage bucket | Recordings and OpenVidu Meet data. `--param bucketName=<name>` uses your own. High Availability adds a second one for metrics and logs (`--param clusterBucketName=<name>`) |
| Service accounts and a storage key | Access of the machines to the bucket |
| Secret Manager secrets | URL and credentials of the stack |
| An SSH key pair | COMMUNITY only. The private key stays in `.openvidu/gcp/` |

If a deploy fails halfway, `ov stack destroy --delete-data` in the directory removes what it created.
