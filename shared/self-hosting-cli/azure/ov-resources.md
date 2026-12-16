| Resource | Notes |
| --- | --- |
| A resource group, `openvidu-<name>-rg` | Holds everything below |
| Virtual machines | One for Single Node; master nodes and a scale set of media nodes for Elastic and High Availability |
| A static public IP and a network security group | The ports OpenVidu needs |
| A load balancer | High Availability only |
| A Storage Account with a Blob container | Recordings and OpenVidu Meet data. `--param storageAccountName=<name>` uses your own, which on High Availability must have a container named `openvidu-clusterdata` |
| A Key Vault, `openvidu-<name>-keyvault` | URL and credentials of the stack |
| An SSH key pair | The private key stays in `.openvidu/azure/` |

If a deploy fails halfway, `ov stack destroy --delete-data` in the directory removes what it created.
