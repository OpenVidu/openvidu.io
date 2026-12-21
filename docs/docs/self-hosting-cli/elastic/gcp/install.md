---
title: "Install OpenVidu Elastic on Google Cloud with the CLI"
description: "Deploy OpenVidu Elastic on Google Cloud with one OpenVidu CLI command: a master node and an autoscaling managed instance group of media nodes."
---

# OpenVidu Elastic installation: Google Cloud Platform

<div class="provider-chip" markdown>

:material-google-cloud:{ .provider-chip-icon } Google Cloud Platform

</div>

--8<-- "self-hosting-cli/common/cli-chip.md"

--8<-- "self-hosting-cli/common/elastic-license-intro.md"

Deploy OpenVidu Elastic on Google Cloud with one command. `ov` creates the machines in your project with your own `gcloud` credentials and Terraform, the machines install OpenVidu, and `ov` waits until it is ready. You get the same services as with the [deployment with scripts](../../../self-hosting/elastic/gcp/install.md), and you operate the stack from your own machine.

!!! info
    Recordings and application data go to Google Cloud Storage, so MinIO and its port `9000` are not used, unless you enable the `v2compatibility` module.

=== "Architecture overview"

    This is what the deployment architecture looks like:

    ![OpenVidu Elastic Google Cloud Platform Architecture](../../../../assets/images/platform/self-hosting/elastic/gcp/elastic-architecture-light.svg#only-light){ .round-corners loading=lazy }
    ![OpenVidu Elastic Google Cloud Platform Architecture](../../../../assets/images/platform/self-hosting/elastic/gcp/elastic-architecture-dark.svg#only-dark){ .round-corners loading=lazy }

    - The Master Node acts as a Load Balancer, managing the traffic and distributing it among the Media Nodes and deployed services in the Master Node.
    - The Master Node has its own Caddy server acting as a Layer 4 (for TURN with TLS and RTMPS) and Layer 7 (for OpenVidu Dashboard, OpenVidu Meet, etc., APIs) reverse proxy.
    - WebRTC traffic (SRTP/SCTP/STUN/TURN) is routed directly to the Media Nodes.
    - A Managed Instance Group of Media Nodes is created to scale the number of Media Nodes based on system load.

## Requirements { #requirements }

--8<-- "self-hosting-cli/gcp/ov-requirements.md"

## Deploy { #deploy }

--8<-- "self-hosting-cli/common/ov-cloud-modes.md"

--8<-- "self-hosting-cli/common/ov-cloud-auto.md"

This deploys one master node and media nodes that scale with the load, in the project `my-project`, with an `sslip.io` name and a Let's Encrypt certificate. Run it from the directory where you want to keep the stack: it creates `./my-stack`, from where you operate the stack.

```console
$ ov stack deploy my-stack --cloud gcp --gcp-project my-project \
    --edition pro --openvidu-pro-license <your-license> --deployment-type elastic \
    --certificate-type letsencrypt --mode auto
── PLAN · nothing below has run ───────────────────────────────────────
This is what ov does in your Google Cloud project my-project (region europe-west2, zone europe-west2-b); --debug shows every command:
…
── end of plan ────────────────────────────────────────────────────────
…
✔ OpenVidu Pro (elastic) is up on Google Cloud
  URL:          https://openvidu-pwvcha-34-153-183-72.sslip.io/
  credentials:  gcloud secrets versions access latest --secret=openvidu-my-stack-OPENVIDU_URL --project=my-project  (every secret starts with openvidu-my-stack-)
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

--8<-- "self-hosting-cli/gcp/ov-domain.md"

### Assisted mode { #assisted-mode }

Run the same command with `--mode assisted` instead of `--mode auto`:

```bash
ov stack deploy my-stack --cloud gcp --gcp-project my-project \
  --edition pro --openvidu-pro-license <your-license> --deployment-type elastic \
  --certificate-type letsencrypt --mode assisted
```

--8<-- "self-hosting-cli/gcp/ov-assisted.md"

### What the deploy creates { #what-the-deploy-creates }

--8<-- "self-hosting-cli/gcp/ov-deploy-plan.md"

--8<-- "self-hosting-cli/gcp/ov-resources.md"

## Configure your application { #configure-your-application }

--8<-- "self-hosting-cli/gcp/ov-access.md"

## Operate the stack { #operate-the-stack }

--8<-- "self-hosting-cli/common/ov-cloud-operate.md"

### Administer the stack

[Administration](admin.md) covers what is particular to Google Cloud: scaling the media nodes, changing the size of the machines, operating the stack from another machine, and destroying it.

Run these commands from the stack's directory. For everything else, see [Operate a stack](../../operations.md).

## Troubleshooting { #troubleshooting }

--8<-- "self-hosting-cli/gcp/troubleshooting.md"
