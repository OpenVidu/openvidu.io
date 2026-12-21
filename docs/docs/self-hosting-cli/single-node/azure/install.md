---
title: "Install OpenVidu Single Node on Azure with the CLI"
description: "Deploy OpenVidu Single Node COMMUNITY or PRO on Azure with one command of the OpenVidu CLI, then operate and destroy the stack from its directory."
---

# OpenVidu Single Node installation: Azure

<div class="provider-chip" markdown>

:material-microsoft-azure:{ .provider-chip-icon } Azure

</div>

--8<-- "self-hosting-cli/common/cli-chip.md"

Deploy OpenVidu on Azure with one command. `ov` creates the machine in your subscription with your own `az` CLI, the machine installs OpenVidu, and `ov` waits until it is ready. You get the same services as with the [deployment with scripts](../../../self-hosting/single-node/azure/install.md), and you operate the stack from your own machine.

--8<-- "self-hosting-cli/common/single-node-pro-license-intro.md"

=== "Architecture overview"

    This is what the deployment architecture looks like:

    ![OpenVidu Single Node Azure Architecture](../../../../assets/images/platform/self-hosting/single-node/azure/single-node-architecture-light.svg#only-light){ .round-corners loading=lazy }
    ![OpenVidu Single Node Azure Architecture](../../../../assets/images/platform/self-hosting/single-node/azure/single-node-architecture-dark.svg#only-dark){ .round-corners loading=lazy }

## Requirements

--8<-- "self-hosting-cli/azure/ov-requirements.md"

## Deploy

--8<-- "self-hosting-cli/common/ov-cloud-modes.md"

--8<-- "self-hosting-cli/common/ov-cloud-auto.md"

This deploys OpenVidu on one virtual machine in `northeurope`, with an `sslip.io` name and a Let's Encrypt certificate. Run it from the directory where you want to keep the stack: it creates `./my-stack`, from where you operate the stack.

=== "OpenVidu **COMMUNITY**{ .openvidu-tag .openvidu-community-tag }"

    ```console
    $ ov stack deploy my-stack --cloud azure --azure-location northeurope \
        --certificate-type letsencrypt --mode auto
    ── PLAN · nothing below has run ───────────────────────────────────────
    This is what ov does in your Azure subscription (location northeurope); --debug shows every command:
    …
    ── end of plan ────────────────────────────────────────────────────────

    Run these in your account? Only yes or y goes ahead [y/N]: yes
    …
    ✔ OpenVidu Community (single node) is up on Azure
      URL:          https://openvidu-uz8g9o-20-238-49-152.sslip.io/
      credentials:  az keyvault secret show --vault-name ov-my-stack-keyvault --name OPENVIDU-URL --query value -o tsv
      SSH:          ubuntu@20.238.49.152 (key .openvidu/azure/ov-my-stack-key.pem)
    ```

    OpenVidu runs on Docker Compose.

=== "OpenVidu **PRO**{ .openvidu-tag .openvidu-pro-tag }"

    ```console
    $ ov stack deploy my-stack --cloud azure --azure-location northeurope \
        --edition pro --openvidu-pro-license <your-license> \
        --certificate-type letsencrypt --mode auto
    …
    ✔ OpenVidu Pro (single node) is up on Azure
      URL:          https://openvidu-j064da-104-41-221-2.sslip.io/
      credentials:  az keyvault secret show --vault-name ov-my-stack-keyvault --name OPENVIDU-URL --query value -o tsv
    ```

    OpenVidu PRO runs on Kubernetes. Its services keep starting for a few minutes after the deploy. This waits for them:

    ```bash
    cd my-stack
    ov stack status --wait --wait-timeout 15m
    ```

    `--param clusterApiAllowedCidr=<cidr>` chooses who can reach port 6443, which gives full control of the stack. It is open to everyone by default: **restrict it in production**.

### Use your own domain { #use-your-own-domain }

--8<-- "self-hosting-cli/azure/ov-domain.md"

### Assisted mode { #assisted-mode }

Run the same command with `--mode assisted` instead of `--mode auto`:

```bash
ov stack deploy my-stack --cloud azure --azure-location northeurope \
  --certificate-type letsencrypt --mode assisted
```

--8<-- "self-hosting-cli/azure/ov-assisted.md"

### What the deploy creates { #what-the-deploy-creates }

--8<-- "self-hosting-cli/azure/ov-deploy-plan.md"

--8<-- "self-hosting-cli/azure/ov-resources.md"

## Configure your application { #configure-your-application }

--8<-- "self-hosting-cli/azure/ov-access.md"

## Operate the stack { #operate-the-stack }

--8<-- "self-hosting-cli/common/ov-cloud-operate.md"

### Administer the stack

[Administration](admin.md) covers what is particular to Azure: changing the size of the machine, operating the stack from another machine, and destroying it.

Run these commands from the stack's directory. For everything else, see [Operate a stack](../../operations.md).

## Troubleshooting

--8<-- "self-hosting-cli/azure/troubleshooting.md"
