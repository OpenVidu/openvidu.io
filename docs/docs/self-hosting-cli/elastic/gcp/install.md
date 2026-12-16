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

One command creates the machines and installs OpenVidu on them, with **your own `terraform` and `gcloud` credentials**. You then operate the stack from your own machine with `ov`.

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

=== "Auto"

    --8<-- "self-hosting-cli/common/ov-cloud-auto.md"

    The stack lives in its own empty directory.

    ```bash
    mkdir openvidu && cd openvidu
    ov stack deploy openvidu --cloud gcp --gcp-project my-project \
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

    To change the count later, see [Scale the media nodes](admin.md#scale-the-media-nodes).

=== "Assisted"

    **Run the deploy with `--mode assisted`**; every other flag is as in the Auto tab:

    ```bash
    mkdir openvidu && cd openvidu
    ov stack deploy openvidu --cloud gcp --gcp-project my-project \
      --edition pro --openvidu-pro-license <your-license> --deployment-type elastic \
      --certificate-type letsencrypt --mode assisted
    ```

    --8<-- "self-hosting-cli/gcp/ov-assisted.md"

## Use your own domain { #use-your-own-domain }

--8<-- "self-hosting-cli/gcp/ov-domain.md"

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
