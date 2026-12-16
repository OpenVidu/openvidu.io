`ov` shows its plan and asks before creating anything. The deploy:

1. Creates an SSH key pair for the stack (`.openvidu/azure/`).
2. Renders the Bicep template.
3. Creates the resource group, `openvidu-<name>-rg`.
4. Creates the deployment with the machines.
5. Waits until OpenVidu is up and registers the stack in your directory.

It takes about 4 minutes for the machines, plus the installation of OpenVidu, and ends by printing the URL of the stack and the command that reads its credentials.

The default sizes, and the parameters that change them:

| Machine | Size | Parameter |
| --- | --- | --- |
| Single Node | `Standard_D4s_v3` | `--param instanceType=<size>` |
| Master node | `Standard_D4s_v3` | `--param masterNodeInstanceType=<size>` |
| Media node | `Standard_F8s_v2` | `--param mediaNodeInstanceType=<size>` |
