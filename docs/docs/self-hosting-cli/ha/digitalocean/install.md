---
title: "Install OpenVidu HA on DigitalOcean with the CLI"
description: "Deploy OpenVidu High Availability on DigitalOcean with one command of the OpenVidu CLI: four masters behind a load balancer, then operate it."
---

# OpenVidu High Availability installation: DigitalOcean

<div class="provider-chip" markdown>

:material-digital-ocean:{ .provider-chip-icon } DigitalOcean

</div>

--8<-- "self-hosting-cli/common/cli-chip.md"

--8<-- "self-hosting-cli/common/ha-license-intro.md"

Deploy OpenVidu High Availability on DigitalOcean with one command. `ov` creates the four master nodes, the load balancer and the media nodes in your account with your own cloud tools and credentials, the machines install OpenVidu, and `ov` waits until it is ready. You get everything the [deployment with scripts](../../../self-hosting/ha/digitalocean/install.md) gives you, and you operate the stack from your own machine.

=== "Architecture overview"

    This is what the deployment architecture looks like:

    ![OpenVidu High Availability DigitalOcean Architecture](../../../../assets/images/platform/self-hosting/ha/digitalocean/ha-architecture-light.svg#only-light){ .round-corners loading=lazy }
    ![OpenVidu High Availability DigitalOcean Architecture](../../../../assets/images/platform/self-hosting/ha/digitalocean/ha-architecture-dark.svg#only-dark){ .round-corners loading=lazy }

    - The Load Balancer distributes HTTPS traffic to the Master Nodes.
    - If RTMP media is ingested, the Load Balancer also routes this traffic to the Master Nodes, which act as a bridge.
    - WebRTC traffic (SRTP/SCTP/STUN/TURN) is routed directly to the Media Nodes.
    - 4 fixed Droplets are created for the Master Nodes. It must always be 4 Master Nodes to ensure high availability.

## Requirements

--8<-- "self-hosting-cli/digitalocean/ov-requirements.md"

For production, High Availability also needs **your own domain and its certificate** (see [Deploy](#deploy)).

## Deploy

--8<-- "self-hosting-cli/common/ov-cloud-modes.md"

--8<-- "self-hosting-cli/common/ov-cloud-auto.md"

Give `ov` your API token and Spaces keys:

```bash
export DIGITALOCEAN_TOKEN=<token>
export SPACES_ACCESS_KEY_ID=<key> SPACES_SECRET_ACCESS_KEY=<secret>
```

This deploys four master nodes behind a load balancer and media nodes that scale with the load, in `ams3`. To try it out, it uses a self-signed certificate and no domain. Run it from the directory where you want to keep the stack: it creates `./my-stack`, from where you operate the stack.

```console
$ ov stack deploy my-stack --cloud digitalocean \
    --edition pro --openvidu-pro-license <your-license> --deployment-type ha \
    --certificate-type selfsigned --mode auto
…
   ✓ Create the machines on DigitalOcean
…
   · waiting for OpenVidu to come up (2m15s elapsed): OpenVidu is still installing
…
   ✓ Wait for the machines to deploy OpenVidu
…
   ✓ Register the stack

✔ OpenVidu Pro (high availability) is up on DigitalOcean
```

--8<-- "self-hosting-cli/common/ov-ha-certificate.md"

With your own domain, **create the `A` record as soon as the deploy prints it**, while OpenVidu installs. Until it resolves, `ov stack status --wait` reports `URL not answering yet`. Without `--domain-name`, the stack uses an `sslip.io` name and needs no record.

The services keep starting for a few minutes after the deploy. This waits for every node and service:

```bash
cd my-stack
ov stack status --wait --wait-timeout 20m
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

### Assisted mode { #assisted-mode }

Run the same command with `--mode assisted` instead of `--mode auto`:

```bash
ov stack deploy my-stack --cloud digitalocean \
  --edition pro --openvidu-pro-license <your-license> --deployment-type ha \
  --certificate-type selfsigned --mode assisted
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
