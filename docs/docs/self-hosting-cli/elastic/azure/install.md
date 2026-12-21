---
title: "Install OpenVidu Elastic on Azure with the CLI"
description: "Deploy OpenVidu Elastic on Azure with one command of the OpenVidu CLI: a master node and an autoscaling scale set of media nodes."
---

# OpenVidu Elastic installation: Azure

<div class="provider-chip" markdown>

:material-microsoft-azure:{ .provider-chip-icon } Azure

</div>

--8<-- "self-hosting-cli/common/cli-chip.md"

--8<-- "self-hosting-cli/common/elastic-license-intro.md"

Deploy OpenVidu Elastic on Azure with one command. `ov` creates the machines in your subscription with your own `az` CLI, the machines install OpenVidu, and `ov` waits until it is ready. You get the same services as with the [deployment with scripts](../../../self-hosting/elastic/azure/install.md), and you operate the stack from your own machine.

!!! info
    Recordings and application data go to Azure Blob Storage, so MinIO and its port `9000` are not used, unless you enable the `v2compatibility` module.

=== "Architecture overview"

    This is what the deployment architecture looks like:

    ![OpenVidu Elastic Azure Architecture](../../../../assets/images/platform/self-hosting/elastic/azure/elastic-architecture-light.svg#only-light){ .round-corners loading=lazy }
    ![OpenVidu Elastic Azure Architecture](../../../../assets/images/platform/self-hosting/elastic/azure/elastic-architecture-dark.svg#only-dark){ .round-corners loading=lazy }

    - The Master Node acts as a Load Balancer, managing the traffic and distributing it among the Media Nodes and deployed services in the Master Node.
    - The Master Node has its own Caddy server acting as a Layer 4 (for TURN with TLS and RTMPS) and Layer 7 (for OpenVidu Dashboard, OpenVidu Meet, etc., APIs) reverse proxy.
    - WebRTC traffic (SRTP/SCTP/STUN/TURN) is routed directly to the Media Nodes.
    - A Virtual Machine Scale Set (VMSS) of Media Nodes is created to scale the number of Media Nodes based on the system load.

## Requirements

--8<-- "self-hosting-cli/azure/ov-requirements.md"

## Deploy

--8<-- "self-hosting-cli/common/ov-cloud-modes.md"

--8<-- "self-hosting-cli/common/ov-cloud-auto.md"

This deploys one master node and media nodes that scale with the load, in `northeurope`, with an `sslip.io` name and a Let's Encrypt certificate. Run it from the directory where you want to keep the stack: it creates `./my-stack`, from where you operate the stack.

```console
$ ov stack deploy my-stack --cloud azure --azure-location northeurope \
    --edition pro --openvidu-pro-license <your-license> --deployment-type elastic \
    --certificate-type letsencrypt --mode auto
── PLAN · nothing below has run ───────────────────────────────────────
This is what ov does in your Azure subscription (location northeurope); --debug shows every command:
…
── end of plan ────────────────────────────────────────────────────────
…
✔ OpenVidu Pro (elastic) is up on Azure
  URL:          https://openvidu-i4mxo8-52-138-152-30.sslip.io/
  credentials:  az keyvault secret show --vault-name ov-my-stack-keyvault --name OPENVIDU-URL --query value -o tsv
```

Its services keep starting for a few minutes after the deploy. This waits for them:

```bash
cd my-stack
ov stack status --wait --wait-timeout 15m
```

These options change the media nodes and the access to the stack:

| <div style="width:21em">Option</div> | What it does |
| --- | --- |
| `--param minNumberOfMediaNodes=<n>` | Fewest media nodes. |
| `--param maxNumberOfMediaNodes=<n>` | Most media nodes. |
| `--param fixedNumberOfMediaNodes=<n>` | Exactly that many media nodes, with no autoscaling. |
| `--param clusterApiAllowedCidr=<cidr>` | Who can reach port 6443, which gives full control of the stack. Open to everyone by default: **restrict it in production**. |

To change the count later, see [Scale the media nodes](admin.md#scale-the-media-nodes).

### Use your own domain { #use-your-own-domain }

--8<-- "self-hosting-cli/azure/ov-domain.md"

### Assisted mode { #assisted-mode }

Run the same command with `--mode assisted` instead of `--mode auto`:

```bash
ov stack deploy my-stack --cloud azure --azure-location northeurope \
  --edition pro --openvidu-pro-license <your-license> --deployment-type elastic \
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

[Administration](admin.md) covers what is particular to Azure: scaling the media nodes, changing the size of the machines, operating the stack from another machine, and destroying it.

Run these commands from the stack's directory. For everything else, see [Operate a stack](../../operations.md).

## Troubleshooting

--8<-- "self-hosting-cli/azure/troubleshooting.md"
