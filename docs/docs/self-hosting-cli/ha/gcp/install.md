---
title: "Install OpenVidu HA on Google Cloud with the CLI"
description: "Deploy OpenVidu High Availability on Google Cloud with one OpenVidu CLI command: four master nodes behind a load balancer and autoscaling media nodes."
---

# OpenVidu High Availability installation: Google Cloud Platform

<div class="provider-chip" markdown>

:material-google-cloud:{ .provider-chip-icon } Google Cloud Platform

</div>

--8<-- "self-hosting-cli/common/cli-chip.md"

--8<-- "self-hosting-cli/common/ha-license-intro.md"

One command creates the machines and installs OpenVidu on them, with **your own `terraform` and `gcloud` credentials**. You then operate the stack from your own machine with `ov`.

!!! info
    Recordings and application data go to Google Cloud Storage, so MinIO and its port `9000` are not used, unless you enable the `v2compatibility` module.

=== "Architecture overview"

    This is what the deployment architecture looks like:

    ![OpenVidu High Availability Google Cloud Platform Architecture](../../../../assets/images/platform/self-hosting/ha/gcp/ha-architecture-light.svg#only-light){ .round-corners loading=lazy }
    ![OpenVidu High Availability Google Cloud Platform Architecture](../../../../assets/images/platform/self-hosting/ha/gcp/ha-architecture-dark.svg#only-dark){ .round-corners loading=lazy }

    - The Load Balancer distributes HTTPS traffic to the Master Nodes.
    - If RTMP media is ingested, the Load Balancer also routes this traffic to the Master Nodes, which act as a bridge.
    - WebRTC traffic (SRTP/SCTP/STUN/TURN) is routed directly to the Media Nodes.
    - 4 fixed Virtual Machine Instances are created for the Master Nodes. It must always be 4 Master Nodes to ensure high availability.
    - A Managed Instance Group of Media Nodes is created to scale the number of Media Nodes based on system load.

## Requirements { #requirements }

--8<-- "self-hosting-cli/gcp/ov-requirements.md"

For production, High Availability also needs **your own domain and its certificate** (see [Deploy](#deploy)).

## Deploy { #deploy }

--8<-- "self-hosting-cli/common/ov-cloud-modes.md"

=== "Auto"

    --8<-- "self-hosting-cli/common/ov-cloud-auto.md"

    The stack lives in its own empty directory.

    ```bash
    mkdir openvidu && cd openvidu
    ov stack deploy openvidu --cloud gcp --gcp-project my-project \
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

    To change the count later, see [Scale the media nodes](admin.md#scale-the-media-nodes).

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
    ov stack deploy openvidu --cloud gcp --gcp-project my-project \
      --edition pro --openvidu-pro-license <your-license> --deployment-type ha \
      --mode assisted
    ```

    --8<-- "self-hosting-cli/gcp/ov-assisted.md"

## What the deploy runs { #what-the-deploy-runs }

--8<-- "self-hosting-cli/gcp/ov-deploy-plan.md"

## What the deploy creates { #what-the-deploy-creates }

--8<-- "self-hosting-cli/gcp/ov-resources.md"

## Access OpenVidu { #access-openvidu }

--8<-- "self-hosting-cli/gcp/ov-access.md"

## Troubleshooting { #troubleshooting }

--8<-- "self-hosting-cli/gcp/troubleshooting.md"

## Next steps { #next-steps }

- [Administer the stack](admin.md): change a parameter, scale the media nodes, operate it from another machine and destroy it.
- [Build your app](../../../build-your-app/index.md) against it, or follow a [tutorial](../../../tutorials/application-server/index.md): it connects with `LIVEKIT_URL`, `LIVEKIT_API_KEY` and `LIVEKIT_API_SECRET` (`ov stack config get livekit-api-key` and `livekit-api-secret` print them).
