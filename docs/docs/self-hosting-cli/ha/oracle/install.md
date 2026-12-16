---
title: "Install OpenVidu HA on Oracle Cloud with the CLI"
description: "Create the machines and deploy OpenVidu High Availability behind a load balancer on Oracle Cloud with the OpenVidu CLI, then operate it."
---

# OpenVidu High Availability installation: Oracle Cloud Infrastructure

--8<-- "self-hosting-cli/oracle/provider-chip.md"

--8<-- "self-hosting-cli/common/cli-chip.md"

--8<-- "self-hosting-cli/common/ha-license-intro.md"

One command creates the machines and installs OpenVidu on them, with **your own `terraform` and OCI API key**. You then operate the stack from your own machine with `ov`.

=== "Architecture overview"

    ![OpenVidu High Availability Oracle Cloud Infrastructure Architecture](../../../../assets/images/platform/self-hosting/ha/oracle/ha-architecture-light.svg#only-light){ .round-corners loading=lazy }
    ![OpenVidu High Availability Oracle Cloud Infrastructure Architecture](../../../../assets/images/platform/self-hosting/ha/oracle/ha-architecture-dark.svg#only-dark){ .round-corners loading=lazy }

    - An OCI Network Load Balancer is the public entry point. It passes HTTPS (443), HTTP (80) and RTMPS (1935) through to the four master nodes.
    - Four master nodes run behind the load balancer; they spread across availability domains and fault domains, so the stack keeps serving with a master, a fault domain, or (in a region of three) an availability domain down.
    - WebRTC traffic (SRTP/SCTP/STUN/TURN) is routed directly to the media nodes, which belong to an autoscaling OCI Instance Pool with a scale-in OCI Function.

## Requirements { #requirements }

--8<-- "self-hosting-cli/oracle/ov-requirements.md"

High Availability may also need:

- **Your own domain and its certificate**, for production. Let's Encrypt and ZeroSSL do **not** work on this topology.
- **The image of the scale-in function**, when the media nodes autoscale outside `eu-madrid-1`. It drains a media node before removing it, and Oracle only runs it from a registry of the same region. Copy `mad.ocir.io/axp2ice0s7el/openvidu-oci-scalein:main` to the [OCI Registry :fontawesome-solid-external-link:{.external-link-icon}](https://docs.oracle.com/en-us/iaas/Content/Registry/Concepts/registryoverview.htm){:target="_blank"} of your region, and pass it with `--param scale_in_function_image=<image>`. With a fixed number of media nodes it is not needed.
- **A public, regional subnet**, if you bring your own network with `--param subnet_ocid=<ocid>` and `--param vcn_ocid=<ocid>`.

## Deploy { #deploy }

--8<-- "self-hosting-cli/common/ov-cloud-modes.md"

=== "Auto"

    --8<-- "self-hosting-cli/common/ov-cloud-auto.md"

    The stack lives in its own empty directory. To try it out, with a self-signed certificate and no domain:

    ```bash
    export OCI_COMPARTMENT_OCID=ocid1.compartment.oc1..<compartment>
    mkdir openvidu && cd openvidu
    ov stack deploy openvidu --cloud oracle --oci-region eu-madrid-1 \
      --edition pro --openvidu-pro-license <your-license> --deployment-type ha \
      --certificate-type selfsigned --mode auto
    ```

    This creates four master nodes behind a load balancer, and media nodes that scale with the load.

    | <div style="width:21em">Option</div> | What it does |
    | --- | --- |
    | `--param minNumberOfMediaNodes=<n>` | Fewest media nodes. |
    | `--param maxNumberOfMediaNodes=<n>` | Most media nodes. |
    | `--param scaleTargetCPU=<percent>` | Average CPU above which a media node is added. |
    | `--set infrastructure.mediaNodes.fixedCount=<n>` | Exactly that many media nodes, with no autoscaling. |
    | `--param clusterApiAllowedCidr=<cidr>` | Who can reach port 6443, which gives full control of the stack. Open to everyone by default: **restrict it in production**. |

    To change the count later, see [Scale the media nodes](admin.md#scale-the-media-nodes).

    For production, use your own domain and certificate, with the paths of its PEM files:

    ```bash
    ov stack deploy openvidu --cloud oracle --oci-region eu-madrid-1 \
      --edition pro --openvidu-pro-license <your-license> --deployment-type ha \
      --domain-name openvidu.example.com --certificate-type owncert \
      --owncert-public-key fullchain.pem \
      --owncert-private-key privkey.pem --mode auto
    ```

    With your own domain, **create the `A` record as soon as the deploy prints it**, while OpenVidu installs. Until it resolves, `ov stack status --wait` reports `URL not answering yet`. Without `--domain-name`, the stack uses an `sslip.io` name and needs no record.

    Then wait until every node and service is ready:

    ```bash
    ov stack status --wait --wait-timeout 20m
    ```

=== "Assisted"

    **Run the deploy with `--mode assisted`**; every other flag is as in the Auto tab:

    ```bash
    export OCI_COMPARTMENT_OCID=ocid1.compartment.oc1..<compartment>
    mkdir openvidu && cd openvidu
    ov stack deploy openvidu --cloud oracle --oci-region eu-madrid-1 \
      --edition pro --openvidu-pro-license <your-license> --deployment-type ha \
      --certificate-type selfsigned --mode assisted
    ```

    --8<-- "self-hosting-cli/oracle/ov-assisted.md"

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
