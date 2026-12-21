A deploy takes five to ten minutes. These are the default sizes of the Droplets, and the options that change them:

| Machine | Size | Option |
| --- | --- | --- |
| Single Node | `s-4vcpu-8gb` (4 vCPU, 8 GB, 160 GB of disk) | `--param instanceType=<slug>` |
| Master node | `s-4vcpu-8gb` | `--param masterNodeInstanceType=<slug>` (`masterNodesInstanceType` on High Availability) |
| Media node | `s-4vcpu-8gb` | `--param mediaNodeInstanceType=<slug>` |
