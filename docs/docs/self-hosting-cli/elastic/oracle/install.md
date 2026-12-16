---
title: "Install OpenVidu Elastic on Oracle Cloud with the CLI"
description: "Create the machines and deploy OpenVidu Elastic with autoscaling media nodes on Oracle Cloud with one command of the OpenVidu CLI, then operate it."
---

# OpenVidu Elastic installation: Oracle Cloud Infrastructure

--8<-- "self-hosting-cli/oracle/provider-chip.md"

--8<-- "self-hosting-cli/common/cli-chip.md"

--8<-- "self-hosting-cli/common/elastic-license-intro.md"

One command creates the machines and installs OpenVidu on them, with **your own `terraform` and OCI API key**. You then operate the stack from your own machine with `ov`.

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

=== "Auto"

    --8<-- "self-hosting-cli/common/ov-cloud-auto.md"

    The stack lives in its own empty directory:

    ```bash
    export OCI_COMPARTMENT_OCID=ocid1.compartment.oc1..<compartment>
    mkdir openvidu && cd openvidu
    ov stack deploy openvidu --cloud oracle --oci-region eu-madrid-1 \
      --edition pro --openvidu-pro-license <your-license> --deployment-type elastic \
      --certificate-type letsencrypt --mode auto
    ```

    This creates one master node, and media nodes that scale with the load.

    | <div style="width:21em">Option</div> | What it does |
    | --- | --- |
    | `--param minNumberOfMediaNodes=<n>` | Fewest media nodes. |
    | `--param maxNumberOfMediaNodes=<n>` | Most media nodes. |
    | `--param scaleTargetCPU=<percent>` | Average CPU above which a media node is added. |
    | `--set infrastructure.mediaNodes.fixedCount=<n>` | Exactly that many media nodes, with no autoscaling. |
    | `--param clusterApiAllowedCidr=<cidr>` | Who can reach port 6443, which gives full control of the stack. Open to everyone by default: **restrict it in production**. |

    To change the count later, see [Scale the media nodes](admin.md#scale-the-media-nodes).

=== "Assisted"

    **Run the deploy with `--mode assisted`**; every other flag is as in the Auto tab:

    ```bash
    export OCI_COMPARTMENT_OCID=ocid1.compartment.oc1..<compartment>
    mkdir openvidu && cd openvidu
    ov stack deploy openvidu --cloud oracle --oci-region eu-madrid-1 \
      --edition pro --openvidu-pro-license <your-license> --deployment-type elastic \
      --certificate-type letsencrypt --mode assisted
    ```

    --8<-- "self-hosting-cli/oracle/ov-assisted.md"

## Use your own domain { #use-your-own-domain }

--8<-- "self-hosting-cli/oracle/ov-domain.md"

## What the deploy runs { #what-the-deploy-runs }

--8<-- "self-hosting-cli/oracle/ov-deploy-plan.md"

## What the deploy creates { #what-the-deploy-creates }

--8<-- "self-hosting-cli/oracle/ov-resources.md"

## Access OpenVidu { #access-openvidu }

--8<-- "self-hosting-cli/oracle/ov-access.md"

## Troubleshooting { #troubleshooting }

--8<-- "self-hosting-cli/oracle/troubleshooting.md"

## Next steps { #next-steps }

- [Administer the stack](admin.md): change a parameter, scale the media nodes, operate it from another machine, destroy it.
- [Build your app](../../../build-your-app/index.md) against it: it connects with `LIVEKIT_URL`, `LIVEKIT_API_KEY` and `LIVEKIT_API_SECRET` (`ov stack config get livekit-api-key` and `livekit-api-secret` print them).
