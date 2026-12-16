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

One command creates the machines and installs OpenVidu on them, with **your own `terraform` and API token**. You then operate the stack from your own machine with `ov`.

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

=== "Auto"

    --8<-- "self-hosting-cli/common/ov-cloud-auto.md"

    The stack lives in its own empty directory.

    ```bash
    mkdir openvidu && cd openvidu
    ov stack deploy openvidu --cloud digitalocean \
      --edition pro --openvidu-pro-license <your-license> --deployment-type ha \
      --mode auto
    ```

    This creates four master nodes behind a load balancer, and media nodes that scale with the load.

    | <div style="width:21em">Option</div> | What it does |
    | --- | --- |
    | `--param minNumberOfMediaNodes=<n>` | Fewest media nodes. |
    | `--param maxNumberOfMediaNodes=<n>` | Most media nodes. |
    | `--set infrastructure.mediaNodes.fixedCount=<n>` | Exactly that many media nodes, with no autoscaling. |
    | `--param clusterApiAllowedCidr=<cidr>` | Who can reach port 6443, which gives full control of the stack. Open to everyone by default: **restrict it in production**. |
    | `--param vpcIpRange=<cidr>` | Range of the VPC, explained below. |

    To change the count later, see [Scale the media nodes](admin.md#scale-the-media-nodes).

    --8<-- "self-hosting-cli/digitalocean/ov-vpc-range.md"

    --8<-- "self-hosting-cli/common/ov-ha-certificate.md"

    With your own domain, **create the `A` record as soon as the deploy prints it**, while OpenVidu installs. Until it resolves, `ov stack status --wait` reports `URL not answering yet`. Without `--domain-name`, the stack uses an `sslip.io` name and needs no record.

    Then wait until every node and service is ready:

    ```bash
    ov stack status --wait --wait-timeout 20m
    ```

=== "Assisted"

    **Run the deploy with `--mode assisted`**; every other flag is as in the Auto tab:

    ```bash
    mkdir openvidu && cd openvidu
    ov stack deploy openvidu --cloud digitalocean \
      --edition pro --openvidu-pro-license <your-license> --deployment-type ha \
      --mode assisted
    ```

    --8<-- "self-hosting-cli/digitalocean/ov-assisted.md"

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
