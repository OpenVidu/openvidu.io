---
title: "Install OpenVidu Elastic on AWS with the CLI"
description: "Create the EC2 machines and deploy OpenVidu Elastic on AWS with one command of the OpenVidu CLI, then operate the stack from its directory."
---

# OpenVidu Elastic installation: AWS

<div class="provider-chip" markdown>

:material-aws:{ .provider-chip-icon } AWS

</div>

--8<-- "self-hosting-cli/common/cli-chip.md"

--8<-- "self-hosting-cli/common/elastic-license-intro.md"

Deploy OpenVidu Elastic on AWS with one command. `ov` creates the machines in your account with your own `aws` CLI, the machines install OpenVidu, and `ov` waits until it is ready. You get the same services as with the [deployment with scripts](../../../self-hosting/elastic/aws/install.md), and you operate the stack from your own machine.

!!! info
    Recordings and application data go to Amazon S3, so MinIO and its port `9000` are not used, unless you enable the `v2compatibility` module.

=== "Architecture overview"

    This is how the architecture of the deployment looks:

    ![OpenVidu Elastic AWS Architecture](../../../../assets/images/platform/self-hosting/elastic/aws/elastic-architecture-light.svg#only-light){ .round-corners loading=lazy }
    ![OpenVidu Elastic AWS Architecture](../../../../assets/images/platform/self-hosting/elastic/aws/elastic-architecture-dark.svg#only-dark){ .round-corners loading=lazy }

    - The Master Node acts as a Load Balancer, managing the traffic and distributing it among the Media Nodes and deployed services in the Master Node.
    - The Master Node has its own Caddy server acting as a Layer 4 (for TURN with TLS and RTMPS) and Layer 7 (for OpenVidu Dashboard, OpenVidu Meet, etc., APIs) reverse proxy.
    - WebRTC traffic (SRTP/SCTP/STUN/TURN) is routed directly to the Media Nodes.
    - An autoscaling group of Media Nodes is created to scale the number of Media Nodes based on the system load.

## Requirements

--8<-- "self-hosting-cli/aws/ov-requirements.md"

## Deploy

--8<-- "self-hosting-cli/common/ov-cloud-modes.md"

--8<-- "self-hosting-cli/common/ov-cloud-auto.md"

This deploys one master node and media nodes that scale with the load, in the default VPC of `us-east-1`, with an `sslip.io` name and a Let's Encrypt certificate. Run it from the directory where you want to keep the stack: it creates `./my-stack`, from where you operate the stack.

```console
$ ov stack deploy my-stack --cloud aws --aws-region us-east-1 \
    --edition pro --openvidu-pro-license <your-license> --deployment-type elastic \
    --certificate-type letsencrypt --mode auto
── PLAN · nothing below has run ───────────────────────────────────────
This is what ov does in your AWS account (region us-east-1); --debug shows every command:
…
── end of plan ────────────────────────────────────────────────────────
…
✔ OpenVidu Pro (elastic) is up on AWS
  URL:          https://openvidu-239b62-51-95-197-8.sslip.io/
  credentials:  aws secretsmanager get-secret-value --secret-id openvidu-elastic-us-east-1-openvidu-my-stack --query SecretString --output text --region us-east-1
```

Its services keep starting for a few minutes after the deploy. This waits for them:

```bash
cd my-stack
ov stack status --wait --wait-timeout 15m
```

These options change the media nodes and the access to the stack:

| <div style="width:21em">Option</div> | What it does |
| --- | --- |
| `--param MinNumberOfMediaNodes=<n>` | Fewest media nodes. |
| `--param MaxNumberOfMediaNodes=<n>` | Most media nodes. |
| `--param FixedNumberOfMediaNodes=<n>` | Exactly that many media nodes, with no autoscaling. |
| `--aws-cluster-api-cidr <cidr>` | Who can reach port 6443, which gives full control of the stack. Open to everyone by default: **restrict it in production**. |

To change the count later, see [Scale the media nodes](admin.md#scale-the-media-nodes).

### Use your own network { #use-your-own-network }

To deploy in a VPC of your own, pass **all three** network parameters:

```bash
ov stack deploy my-stack --cloud aws --aws-region us-east-1 \
  --edition pro --openvidu-pro-license <your-license> --deployment-type elastic \
  --param OpenViduVPC=vpc-0123456789abcdef0 \
  --param OpenViduMasterNodeSubnet=subnet-aaaa1111 \
  --param OpenViduMediaNodeSubnets=subnet-aaaa1111,subnet-bbbb2222 \
  --certificate-type letsencrypt --mode auto
```

The subnets must be public and in that VPC.

### Use your own domain { #use-your-own-domain }

--8<-- "self-hosting-cli/aws/ov-domain.md"

### Assisted mode { #assisted-mode }

Run the same command with `--mode assisted` instead of `--mode auto`:

```bash
ov stack deploy my-stack --cloud aws --aws-region us-east-1 \
  --edition pro --openvidu-pro-license <your-license> --deployment-type elastic \
  --certificate-type letsencrypt --mode assisted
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
