---
title: "Install OpenVidu High Availability on Azure with the CLI"
description: "Deploy OpenVidu High Availability on Azure with the OpenVidu CLI: four master nodes behind a load balancer and an autoscaling scale set of media nodes."
---

# OpenVidu High Availability installation: Azure

<div class="provider-chip" markdown>

:material-microsoft-azure:{ .provider-chip-icon } Azure

</div>

--8<-- "self-hosting-cli/common/cli-chip.md"

--8<-- "self-hosting-cli/common/ha-license-intro.md"

Deploy OpenVidu High Availability on Azure with one command. `ov` creates the machines and the load balancer in your subscription with your own `az` CLI, the machines install OpenVidu, and `ov` waits until it is ready. You get the same services as with the [deployment with scripts](../../../self-hosting/ha/azure/install.md), and you operate the stack from your own machine.

!!! info
    Recordings and application data go to Azure Blob Storage, so MinIO and its port `9000` are not used, unless you enable the `v2compatibility` module.

=== "Architecture overview"

    This is what the deployment architecture looks like:

    ![OpenVidu High Availability Azure Architecture](../../../../assets/images/platform/self-hosting/ha/azure/ha-architecture-light.svg#only-light){ .round-corners loading=lazy }
    ![OpenVidu High Availability Azure Architecture](../../../../assets/images/platform/self-hosting/ha/azure/ha-architecture-dark.svg#only-dark){ .round-corners loading=lazy }

    - The Load Balancer distributes HTTPS traffic to the Master Nodes.
    - If RTMP media is ingested, the Load Balancer also routes this traffic to the Master Nodes, which act as a bridge due to a limitation on Azure.
    - WebRTC traffic (SRTP/SCTP/STUN/TURN) is routed directly to the Media Nodes.
    - 4 fixed Virtual Machine Instances are created for the Master Nodes. It must always be 4 Master Nodes to ensure high availability.
    - A Virtual Machine Scale Set (VMSS) of Media Nodes is created to scale the number of Media Nodes based on the system load.

## Requirements

--8<-- "self-hosting-cli/azure/ov-requirements.md"

High Availability creates five machines at once, so it needs more vCPU quota than a single node: the four master nodes alone take 16 vCPUs of the `Standard_D4s_v3` family.

## Deploy

--8<-- "self-hosting-cli/common/ov-cloud-modes.md"

--8<-- "self-hosting-cli/common/ov-cloud-auto.md"

This deploys four master nodes behind a load balancer and media nodes that scale with the load, in `northeurope`, with an `sslip.io` name and a self-signed certificate to try it out. Run it from the directory where you want to keep the stack: it creates `./my-stack`, from where you operate the stack.

```console
$ ov stack deploy my-stack --cloud azure --azure-location northeurope \
    --edition pro --openvidu-pro-license <your-license> --deployment-type ha \
    --certificate-type selfsigned --mode auto
── PLAN · nothing below has run ───────────────────────────────────────
This is what ov does in your Azure subscription (location northeurope); --debug shows every command:
…
── end of plan ────────────────────────────────────────────────────────
…
✔ OpenVidu Pro (high availability) is up on Azure
```

Its services keep starting for a few minutes after the deploy. This waits for every node and service:

```bash
cd my-stack
ov stack status --wait --wait-timeout 20m
```

These options change the media nodes and the access to the stack:

| <div style="width:21em">Option</div> | What it does |
| --- | --- |
| `--param minNumberOfMediaNodes=<n>` | Fewest media nodes. |
| `--param maxNumberOfMediaNodes=<n>` | Most media nodes. |
| `--param fixedNumberOfMediaNodes=<n>` | Exactly that many media nodes, with no autoscaling. |
| `--param clusterApiAllowedCidr=<cidr>` | Who can reach port 6443, which gives full control of the stack. Open to everyone by default: **restrict it in production**. |

To change the count later, see [Scale the media nodes](admin.md#scale-the-media-nodes).

### Use your own domain and certificate { #use-your-own-domain }

--8<-- "self-hosting-cli/common/ov-ha-certificate.md"

With your own domain, **point it at the load balancer as soon as Azure has created it**. This prints its address, with the resource group and deployment names the plan showed:

```bash
az deployment group show --resource-group <group> --name <deployment> \
  --query properties.outputs.publicIp.value -o tsv
```

Until the domain resolves, `ov stack status --wait` reports `URL not answering yet`. Without `--domain-name`, the stack uses an `sslip.io` name and needs no record.

### Assisted mode { #assisted-mode }

Run the same command with `--mode assisted` instead of `--mode auto`:

```bash
ov stack deploy my-stack --cloud azure --azure-location northeurope \
  --edition pro --openvidu-pro-license <your-license> --deployment-type ha \
  --certificate-type selfsigned --mode assisted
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
