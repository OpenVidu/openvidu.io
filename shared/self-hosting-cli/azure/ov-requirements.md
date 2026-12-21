- The [OpenVidu CLI](/docs/self-hosting-cli/install-cli.md#install-the-openvidu-cli).
- An Azure subscription and the [`az` CLI :fontawesome-solid-external-link:{.external-link-icon}](https://learn.microsoft.com/cli/azure/install-azure-cli){:target="_blank"}, **authenticated** with `az login`.
- A location: `--azure-location` or `$AZURE_LOCATION`.
- Permission to create resource groups and, in them, virtual machines, a public IP, a network security group, a Storage Account and a Key Vault. On Elastic and High Availability, also a load balancer and a scale set.
- **vCPU quota** in that location for `Standard_D4s_v3` and, on Elastic and High Availability, `Standard_F8s_v2` for the media nodes. New subscriptions usually have 10 vCPUs per family. If it is not enough, the deploy stops before creating anything: raise the quota or [choose smaller machines](#what-the-deploy-creates).
- For OpenVidu PRO, your **license**: [create an OpenVidu account :fontawesome-solid-external-link:{.external-link-icon}](/account.md){:target="_blank"} to get one, with a 15-day free trial.

`ov` checks the `az` CLI, your session and the quota before it creates anything. You need no SSH key, and no domain to try it: the stack uses an `sslip.io` name. Use your own domain for anything beyond testing.

??? info "Advanced: the resource group"

    The stack gets its own resource group, `openvidu-<name>-rg`, or `ov-<name>-rg` when the name is long. With the name `my-stack` of these examples, the group is `ov-my-stack-rg` and the Key Vault `ov-my-stack-keyvault`. To use a group of yours, pass `--azure-resource-group`.
