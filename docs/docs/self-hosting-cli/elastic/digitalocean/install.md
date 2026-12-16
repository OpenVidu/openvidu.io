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

One command creates the machines and installs OpenVidu on them, with **your own `terraform` and API token**. You then operate the stack from your own machine with `ov`.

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

=== "Auto"

    --8<-- "self-hosting-cli/common/ov-cloud-auto.md"

    The stack lives in its own empty directory.

    ```bash
    mkdir openvidu && cd openvidu
    ov stack deploy openvidu --cloud digitalocean \
      --edition pro --openvidu-pro-license <your-license> --deployment-type elastic \
      --certificate-type letsencrypt --mode auto
    ```

    This creates one master node, and media nodes that scale with the load.

    | <div style="width:21em">Option</div> | What it does |
    | --- | --- |
    | `--param minNumberOfMediaNodes=<n>` | Fewest media nodes. |
    | `--param maxNumberOfMediaNodes=<n>` | Most media nodes. |
    | `--set infrastructure.mediaNodes.fixedCount=<n>` | Exactly that many media nodes, with no autoscaling. |
    | `--param clusterApiAllowedCidr=<cidr>` | Who can reach port 6443, which gives full control of the stack. Open to everyone by default: **restrict it in production**. |
    | `--param vpcIpRange=<cidr>` | Range of the VPC, explained below. |

    To change the count later, see [Scale the media nodes](admin.md#scale-the-media-nodes).

    --8<-- "self-hosting-cli/digitalocean/ov-vpc-range.md"

=== "Assisted"

    **Run the deploy with `--mode assisted`**; every other flag is as in the Auto tab:

    ```bash
    mkdir openvidu && cd openvidu
    ov stack deploy openvidu --cloud digitalocean \
      --edition pro --openvidu-pro-license <your-license> --deployment-type elastic \
      --certificate-type letsencrypt --mode assisted
    ```

    --8<-- "self-hosting-cli/digitalocean/ov-assisted.md"

## Use your own domain

--8<-- "self-hosting-cli/digitalocean/ov-domain.md"

## What the deploy runs

--8<-- "self-hosting-cli/digitalocean/ov-deploy-plan.md"

## What the deploy creates

--8<-- "self-hosting-cli/digitalocean/ov-resources.md"

## Access OpenVidu

--8<-- "self-hosting-cli/digitalocean/ov-access.md"

## Troubleshooting

--8<-- "self-hosting-cli/digitalocean/troubleshooting.md"

## Next steps

- [Administer the stack](admin.md): scale the media nodes, change a parameter, operate it from another machine, destroy it.
- [Build your app](../../../build-your-app/index.md) against it, or follow a [tutorial](../../../tutorials/application-server/index.md): it connects with `LIVEKIT_URL`, `LIVEKIT_API_KEY` and `LIVEKIT_API_SECRET`.
