A deploy takes about 10 minutes: a few for the machines, and the rest while they install OpenVidu. These are the default sizes of the machines, and the parameters that change them:

| Machine | Size | Parameter |
| --- | --- | --- |
| Single Node | `e2-standard-4` | `--param instanceType=<type>` |
| Master node | `e2-standard-4` | `--param masterNodeInstanceType=<type>` |
| Media node | `e2-standard-8` | `--param mediaNodeInstanceType=<type>` |
