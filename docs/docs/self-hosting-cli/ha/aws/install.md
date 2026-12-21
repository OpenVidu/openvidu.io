---
title: "Install OpenVidu High Availability on AWS with the CLI"
description: "Create the EC2 machines and deploy OpenVidu High Availability on AWS with one command of the OpenVidu CLI, then operate the stack from its directory."
---

# OpenVidu High Availability installation: AWS

<div class="provider-chip" markdown>

:material-aws:{ .provider-chip-icon } AWS

</div>

--8<-- "self-hosting-cli/common/cli-chip.md"

--8<-- "self-hosting-cli/common/ha-license-intro.md"

Deploy OpenVidu High Availability on AWS with one command. `ov` creates the machines and the load balancer in your account with your own `aws` CLI, the machines install OpenVidu, and `ov` waits until it is ready. You get the same services as with the [deployment with scripts](../../../self-hosting/ha/aws/install.md), and you operate the stack from your own machine.

=== "Architecture overview"

    ![OpenVidu High Availability AWS Architecture: all nodes in public subnets](../../../../assets/images/platform/self-hosting/ha/aws/ha-network-public-light.svg#only-light){ .round-corners loading=lazy }
    ![OpenVidu High Availability AWS Architecture: all nodes in public subnets](../../../../assets/images/platform/self-hosting/ha/aws/ha-network-public-dark.svg#only-dark){ .round-corners loading=lazy }

    - Four master nodes run behind a Network Load Balancer that terminates TLS with your ACM certificate and distributes HTTPS traffic to them.
    - An autoscaling group of Media Nodes is created to scale the number of Media Nodes based on the system load.
    - WebRTC traffic (SRTP/SCTP/STUN/TURN) is routed directly to the Media Nodes over UDP, the lowest latency and the best quality.
    - Clients that cannot use UDP relay their media with TURN over TLS on your domain, through the load balancer and the master nodes.

## Requirements

--8<-- "self-hosting-cli/aws/ov-requirements.md"

High Availability also needs:

- A **domain**. If it is in a Route 53 hosted zone of your account, the deploy creates its DNS record.
- An **ACM certificate** for it, in the same region. With the domain in Route 53 the deploy requests it; otherwise, see [Create and configure an AWS certificate](../../how-to-guides/create-configure-AWS-certificate.md).
- A region with **three or more availability zones**: the master nodes go in different zones.
- **EC2 quota** for four `c6a.xlarge` master nodes (16 vCPUs) and the media nodes, `c6a.2xlarge` (8 vCPUs each).

## Deploy

--8<-- "self-hosting-cli/common/ov-cloud-modes.md"

--8<-- "self-hosting-cli/common/ov-cloud-auto.md"

This deploys four master nodes behind a load balancer and media nodes that scale with the load, in the default VPC of `us-east-1`, on your domain. With the domain in a Route 53 hosted zone of your account, the deploy also creates its DNS record and its ACM certificate. Run it from the directory where you want to keep the stack: it creates `./my-stack`, from where you operate the stack.

```bash
ov stack deploy my-stack --cloud aws --aws-region us-east-1 \
  --edition pro --openvidu-pro-license <your-license> --deployment-type ha \
  --domain-name openvidu.example.com --mode auto
```

TLS ends at the load balancer, with the ACM certificate, so `--certificate-type` does not apply.

**If your domain is not in Route 53**, request its certificate first ([Create and configure an AWS certificate](../../how-to-guides/create-configure-AWS-certificate.md)) and add `--param OpenViduCertificateARN=<arn>` to the deploy. As soon as the machines exist, `ov` prints the `CNAME` record that points your domain at the load balancer: create it where the domain's DNS is hosted, while OpenVidu installs.

The services keep starting for a minute or two after the deploy. `ov stack status --wait` waits for every node and service (right after a first deploy, add `--wait-timeout 20m`):

```console
$ cd my-stack
$ ov stack status --wait
note: the stack runs behind a proxy that terminates TLS, so its URL is checked at that proxy: the wait counts nodes and services only
waiting for https://openvidu.example.com to be ready (Ctrl-C to stop)…
…
✔ my-stack is ready (every node and service; its URL answers at the proxy in front of it)
```

These options change the media nodes, the access to the stack and TURN:

| <div style="width:21em">Option</div> | What it does |
| --- | --- |
| `--param MinNumberOfMediaNodes=<n>` | Fewest media nodes. |
| `--param MaxNumberOfMediaNodes=<n>` | Most media nodes. |
| `--aws-cluster-api-cidr <cidr>` | Who can reach port 6443, which gives full control of the stack. Open to everyone by default: **restrict it in production**. |
| `--turn-domain-name <domain>` | Serves TURN over TLS on a domain and load balancer of its own. |
| `--param TurnCertificateARN=<arn>` | Certificate of that TURN domain, when you bring it. |

To change the count later, see [Scale the media nodes](admin.md#scale-the-media-nodes).

### Use your own network { #use-your-own-network }

By default the master nodes go in the default subnets of three or four availability zones. To deploy in a VPC of your own, pass **all three** network parameters, with three or four master subnets in different zones:

```bash
ov stack deploy my-stack --cloud aws --aws-region us-east-1 \
  --edition pro --openvidu-pro-license <your-license> --deployment-type ha \
  --domain-name openvidu.example.com \
  --param OpenViduVPC=vpc-0123456789abcdef0 \
  --param OpenViduMasterNodeSubnets=subnet-aaaa1111,subnet-bbbb2222,subnet-cccc3333,subnet-dddd4444 \
  --param OpenViduMediaNodeSubnets=subnet-aaaa1111,subnet-bbbb2222,subnet-cccc3333,subnet-dddd4444 \
  --mode auto
```

With four zones, the stack survives losing any one of them.

### Assisted mode { #assisted-mode }

Run the same command with `--mode assisted` instead of `--mode auto`:

```bash
ov stack deploy my-stack --cloud aws --aws-region us-east-1 \
  --edition pro --openvidu-pro-license <your-license> --deployment-type ha \
  --domain-name openvidu.example.com --mode assisted
```

--8<-- "self-hosting-cli/aws/ov-assisted.md"

### What the deploy creates { #what-the-deploy-creates }

--8<-- "self-hosting-cli/aws/ov-deploy-plan.md"

--8<-- "self-hosting-cli/aws/ov-resources.md"

## Configure your application { #configure-your-application }

--8<-- "self-hosting-cli/aws/ov-access.md"

## Operate the stack { #operate-the-stack }

--8<-- "self-hosting-cli/common/ov-cloud-operate.md"

### Administer the stack

[Administration](admin.md) covers what is particular to AWS: scaling the media nodes, changing the size of the machines, operating the stack from another machine, and destroying it.

Run these commands from the stack's directory. For everything else, see [Operate a stack](../../operations.md).

## Troubleshooting

--8<-- "self-hosting-cli/aws/troubleshooting.md"
