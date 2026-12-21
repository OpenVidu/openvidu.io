A deploy takes five to ten minutes. Every machine is a `VM.Standard.E4.Flex` with 4 OCPUs by default. These are their memory and the options that change them:

| Machine | Memory | Options |
| --- | --- | --- |
| Single Node | 8 GB on COMMUNITY, 16 GB on PRO | `--param instanceType=<shape>`, `instanceOCPUs=<n>`, `instanceMemory=<gb>` |
| Master node | 16 GB | `--param masterNodeShape=<shape>`, `masterNodeOcpus=<n>`, `masterNodeMemory=<gb>` |
| Media node | 16 GB | `--param mediaNodeShape=<shape>`, `mediaNodeOcpus=<n>`, `mediaNodeMemory=<gb>` |
