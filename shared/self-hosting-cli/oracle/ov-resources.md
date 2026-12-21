Everything the deploy creates in your tenancy:

| Resource | Notes |
| --- | --- |
| Compute instances | One for Single Node; master nodes and a pool of media nodes for Elastic and High Availability |
| A virtual cloud network, a subnet and network security groups | The ports OpenVidu needs. `--param subnet_ocid=<ocid>` and `--param vcn_ocid=<ocid>` use your own |
| A network load balancer | High Availability only |
| An Object Storage bucket and a Customer Secret Key | Recordings and OpenVidu Meet data. `--param bucketName=<name>` uses your own (`bucketAppDataName` and `bucketClusterDataName` on High Availability) |
| A KMS vault | URL and credentials of the stack. `--oci-vault` uses your own |
| An instance pool and a scale-in function | Elastic and High Availability only, when the media nodes autoscale |
| Dynamic groups and policies | Permissions of the machines |
| An SSH key pair | See [Log in to a machine](#log-in-to-a-machine) |

If a deploy fails halfway, `ov stack destroy --delete-data` in the stack's directory removes what it created.
