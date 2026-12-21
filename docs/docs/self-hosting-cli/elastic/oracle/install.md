---
title: "Install OpenVidu Elastic on Oracle Cloud with the CLI"
description: "Create the machines and deploy OpenVidu Elastic with autoscaling media nodes on Oracle Cloud with one command of the OpenVidu CLI, then operate it."
---

# OpenVidu Elastic installation: Oracle Cloud Infrastructure

--8<-- "self-hosting-cli/oracle/provider-chip.md"

--8<-- "self-hosting-cli/common/cli-chip.md"

--8<-- "self-hosting-cli/common/elastic-license-intro.md"

Deploy OpenVidu Elastic on Oracle Cloud with one command. `ov` creates the master node and the media nodes in your tenancy with your own cloud tools and credentials, the machines install OpenVidu, and `ov` waits until it is ready. You get everything the [deployment with scripts](../../../self-hosting/elastic/oracle/install.md) gives you, and you operate the stack from your own machine.

=== "Architecture overview"

    ![OpenVidu Elastic Oracle Cloud Infrastructure Architecture](../../../../assets/images/platform/self-hosting/elastic/oracle/elastic-architecture-light.svg#only-light){ .round-corners loading=lazy }
    ![OpenVidu Elastic Oracle Cloud Infrastructure Architecture](../../../../assets/images/platform/self-hosting/elastic/oracle/elastic-architecture-dark.svg#only-dark){ .round-corners loading=lazy }

    - The master node runs a Caddy reverse proxy (Layer 4 for TURN with TLS and RTMPS, Layer 7 for the APIs, OpenVidu Dashboard and OpenVidu Meet) and distributes traffic to the media nodes.
    - WebRTC traffic (SRTP/SCTP/STUN/TURN) is routed directly to the media nodes.
    - Media nodes belong to an OCI Instance Pool. Scale-out is handled by its autoscaling configuration; scale-in is delegated to an OCI Function that gracefully drains a media node before terminating it.

## Requirements { #requirements }

--8<-- "self-hosting-cli/oracle/ov-requirements.md"

Elastic may also need:

- **The image of the scale-in function**, when the media nodes autoscale outside `eu-madrid-1`. It drains a media node before removing it, and Oracle only runs it from a registry of the same region. Copy `mad.ocir.io/axp2ice0s7el/openvidu-oci-scalein:main` to the [OCI Registry :fontawesome-solid-external-link:{.external-link-icon}](https://docs.oracle.com/en-us/iaas/Content/Registry/Concepts/registryoverview.htm){:target="_blank"} of your region, and pass it with `--param scale_in_function_image=<image>`. With a fixed number of media nodes it is not needed.

## Deploy { #deploy }

--8<-- "self-hosting-cli/common/ov-cloud-modes.md"

--8<-- "self-hosting-cli/common/ov-cloud-auto.md"

Give `ov` the compartment to deploy in:

```bash
export OCI_COMPARTMENT_OCID=ocid1.compartment.oc1..<compartment>
```

This deploys one master node and media nodes that scale with the load, in `eu-madrid-1`, with an `sslip.io` name and a Let's Encrypt certificate. Run it from the directory where you want to keep the stack: it creates `./my-stack`, from where you operate the stack.

```console
$ ov stack deploy my-stack --cloud oracle --oci-region eu-madrid-1 \
    --edition pro --openvidu-pro-license <your-license> --deployment-type elastic \
    --certificate-type letsencrypt --mode auto
…
   ✓ Create the machines on Oracle Cloud
…
   ✓ Wait for the machines to deploy OpenVidu
…
   ✓ Register the stack

✔ OpenVidu Pro (elastic) is up on Oracle Cloud
  URL:          https://openvidu-m3l4vn-203-0-113-30.sslip.io/
```

The services keep starting for a few minutes after the deploy. `ov stack status --wait` waits for every node and service:

```console
$ cd my-stack
$ ov stack status --wait --wait-timeout 10m
waiting for https://openvidu-m3l4vn-203-0-113-30.sslip.io to be ready (Ctrl-C to stop)…
✔ my-stack is ready (https://openvidu-m3l4vn-203-0-113-30.sslip.io)
```

These options change the media nodes and the access to the stack:

| <div style="width:21em">Option</div> | What it does |
| --- | --- |
| `--param minNumberOfMediaNodes=<n>` | Fewest media nodes. |
| `--param maxNumberOfMediaNodes=<n>` | Most media nodes. |
| `--param scaleTargetCPU=<percent>` | Average CPU above which a media node is added. |
| `--param fixedNumberOfMediaNodes=<n>` | Exactly that many media nodes, with no autoscaling. |
| `--param clusterApiAllowedCidr=<cidr>` | Who can reach port 6443, which gives full control of the stack. Open to everyone by default: **restrict it in production**. |

To change the count later, see [Scale the media nodes](admin.md#scale-the-media-nodes).

### Use your own domain { #use-your-own-domain }

--8<-- "self-hosting-cli/oracle/ov-domain.md"

### Assisted mode { #assisted-mode }

Run the same command with `--mode assisted` instead of `--mode auto`:

```bash
ov stack deploy my-stack --cloud oracle --oci-region eu-madrid-1 \
  --edition pro --openvidu-pro-license <your-license> --deployment-type elastic \
  --certificate-type letsencrypt --mode assisted
```

--8<-- "self-hosting-cli/oracle/ov-assisted.md"

### What the deploy creates { #what-the-deploy-creates }

--8<-- "self-hosting-cli/oracle/ov-deploy-plan.md"

--8<-- "self-hosting-cli/oracle/ov-resources.md"

## Configure your application { #configure-your-application }

--8<-- "self-hosting-cli/oracle/ov-access.md"

## Operate the stack { #operate-the-stack }

--8<-- "self-hosting-cli/common/ov-cloud-operate.md"

### Administer the stack { #administer-the-stack }

[Administration](admin.md) covers what is particular to Oracle Cloud: scaling the media nodes, changing the size of the machines, operating the stack from another machine, and destroying it.

Run these commands from the stack's directory. For everything else, see [Operate a stack](../../operations.md).

## Troubleshooting { #troubleshooting }

--8<-- "self-hosting-cli/oracle/troubleshooting.md"
