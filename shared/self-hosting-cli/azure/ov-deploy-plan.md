A deploy takes about 10 minutes: a few for the machines, and the rest while they install OpenVidu. These are the default sizes of the machines, and the parameters that change them:

| Machine | Size | Parameter |
| --- | --- | --- |
| Single Node | `Standard_D4s_v3` | `--param instanceType=<size>` |
| Master node | `Standard_D4s_v3` | `--param masterNodeInstanceType=<size>` |
| Media node | `Standard_F8s_v2` | `--param mediaNodeInstanceType=<size>` |
