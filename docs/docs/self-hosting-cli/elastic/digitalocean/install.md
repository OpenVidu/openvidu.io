---
title: "Install OpenVidu Elastic on DigitalOcean with the CLI"
description: "Deploy OpenVidu Elastic on DigitalOcean with one command of the OpenVidu CLI: a master and an autoscaling media-node pool, then operate it."
---

# OpenVidu Elastic installation: DigitalOcean

<div class="provider-chip" markdown>

:material-digital-ocean:{ .provider-chip-icon } DigitalOcean

</div>

--8<-- "self-hosting-cli/common/cli-chip.md"

--8<-- "self-hosting-cli/common/elastic-license-intro.md"

Deploy OpenVidu Elastic on DigitalOcean with one command. `ov` creates the master node and the media nodes in your account with your own cloud tools and credentials, the machines install OpenVidu, and `ov` waits until it is ready. You get everything the [deployment with scripts](../../../self-hosting/elastic/digitalocean/install.md) gives you, and you operate the stack from your own machine.

=== "Architecture overview"

    This is what the deployment architecture looks like:

    ![OpenVidu Elastic DigitalOcean Architecture](../../../../assets/images/platform/self-hosting/elastic/digitalocean/elastic-architecture-light.svg#only-light){ .round-corners loading=lazy }
    ![OpenVidu Elastic DigitalOcean Architecture](../../../../assets/images/platform/self-hosting/elastic/digitalocean/elastic-architecture-dark.svg#only-dark){ .round-corners loading=lazy }

    - The Master Node acts as a Load Balancer, managing the traffic and distributing it among the Media Nodes and deployed services in the Master Node.
    - The Master Node has its own Caddy server acting as a Layer 4 (for TURN with TLS and RTMPS) and Layer 7 (for OpenVidu Dashboard, OpenVidu Meet, etc., APIs) reverse proxy.
    - WebRTC traffic (SRTP/SCTP/STUN/TURN) is routed directly to the Media Nodes.

## Requirements

--8<-- "self-hosting-cli/digitalocean/ov-requirements.md"

## Deploy

--8<-- "self-hosting-cli/common/ov-cloud-modes.md"

--8<-- "self-hosting-cli/common/ov-cloud-auto.md"

Give `ov` your API token and Spaces keys:

```bash
export DIGITALOCEAN_TOKEN=<token>
export SPACES_ACCESS_KEY_ID=<key> SPACES_SECRET_ACCESS_KEY=<secret>
```

This deploys one master node and media nodes that scale with the load, in `ams3`, with an `sslip.io` name and a Let's Encrypt certificate. Run it from the directory where you want to keep the stack: it creates `./my-stack`, from where you operate the stack.

```console
$ ov stack deploy my-stack --cloud digitalocean \
    --edition pro --openvidu-pro-license <your-license> --deployment-type elastic \
    --certificate-type letsencrypt --mode auto
…
   ✓ Create the machines on DigitalOcean
…
   · waiting for OpenVidu to come up (3m14s elapsed): OpenVidu is still installing
   · OpenVidu is up
   ✓ Wait for the machines to deploy OpenVidu
…
   ✓ Register the stack

✔ OpenVidu Pro (elastic) is up on DigitalOcean
  URL:          https://openvidu-7qr30p-203-0-113-30.sslip.io/
```

The services keep starting for a few minutes after the deploy. This waits for every node and service:

```bash
cd my-stack
ov stack status --wait --wait-timeout 10m
```

These options change the media nodes, the access to the stack and its network:

| <div style="width:21em">Option</div> | What it does |
| --- | --- |
| `--param minNumberOfMediaNodes=<n>` | Fewest media nodes. |
| `--param maxNumberOfMediaNodes=<n>` | Most media nodes. |
| `--param fixedNumberOfMediaNodes=<n>` | Exactly that many media nodes, with no autoscaling. |
| `--param clusterApiAllowedCidr=<cidr>` | Who can reach port 6443, which gives full control of the stack. Open to everyone by default: **restrict it in production**. |
| `--param vpcIpRange=<cidr>` | Range of the VPC, explained below. |

To change the count later, see [Scale the media nodes](admin.md#scale-the-media-nodes).

--8<-- "self-hosting-cli/digitalocean/ov-vpc-range.md"

### Use your own domain { #use-your-own-domain }

--8<-- "self-hosting-cli/digitalocean/ov-domain.md"

### Assisted mode { #assisted-mode }

Run the same command with `--mode assisted` instead of `--mode auto`:

```bash
ov stack deploy my-stack --cloud digitalocean \
  --edition pro --openvidu-pro-license <your-license> --deployment-type elastic \
  --certificate-type letsencrypt --mode assisted
```

--8<-- "self-hosting-cli/digitalocean/ov-assisted.md"

### What the deploy creates { #what-the-deploy-creates }

--8<-- "self-hosting-cli/digitalocean/ov-deploy-plan.md"

--8<-- "self-hosting-cli/digitalocean/ov-resources.md"

## Configure your application { #configure-your-application }

--8<-- "self-hosting-cli/digitalocean/ov-access.md"

## Operate the stack { #operate-the-stack }

--8<-- "self-hosting-cli/common/ov-cloud-operate.md"

### Administer the stack

[Administration](admin.md) covers what is particular to DigitalOcean: scaling the media nodes, changing the size of the Droplets, operating the stack from another machine, and destroying it.

Run these commands from the stack's directory. For everything else, see [Operate a stack](../../operations.md).

## Troubleshooting

--8<-- "self-hosting-cli/digitalocean/troubleshooting.md"
