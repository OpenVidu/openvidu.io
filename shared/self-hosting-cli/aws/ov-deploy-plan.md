A deploy takes about 10 minutes. These are the default sizes of the machines, and the options that change them:

| Machine | Size | Option |
| --- | --- | --- |
| Single Node | `c6a.xlarge` | `--aws-instance-type <type>` |
| Master node | `c6a.xlarge` | `--param MasterNodeInstanceType=<type>` |
| Media node | `c6a.2xlarge` | `--param MediaNodeInstanceType=<type>` |

If the region does not offer a default size, the deploy uses an equivalent one and says so.
