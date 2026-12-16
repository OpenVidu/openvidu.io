---
title: "Install OpenVidu Single Node on Oracle Cloud with the CLI"
description: "Create the machine and deploy OpenVidu Single Node Community or PRO on Oracle Cloud with one command of the OpenVidu CLI, then operate it."
---

# OpenVidu Single Node installation: Oracle Cloud Infrastructure

--8<-- "self-hosting-cli/oracle/provider-chip.md"

--8<-- "self-hosting-cli/common/cli-chip.md"

One command creates the machine and installs OpenVidu on it, with **your own `terraform` and OCI API key**. You then operate the stack from your own machine with `ov`.

--8<-- "self-hosting-cli/common/single-node-pro-license-intro.md"

=== "Architecture overview"

    ![OpenVidu Single Node Oracle Cloud Infrastructure Architecture](../../../../assets/images/platform/self-hosting/single-node/oracle/single-node-architecture-light.svg#only-light){ .round-corners loading=lazy }
    ![OpenVidu Single Node Oracle Cloud Infrastructure Architecture](../../../../assets/images/platform/self-hosting/single-node/oracle/single-node-architecture-dark.svg#only-dark){ .round-corners loading=lazy }

## Requirements { #requirements }

--8<-- "self-hosting-cli/oracle/ov-requirements.md"

## Deploy { #deploy }

--8<-- "self-hosting-cli/common/ov-cloud-modes.md"

=== "Auto"

    --8<-- "self-hosting-cli/common/ov-cloud-auto.md"

    The stack lives in its own empty directory. Choose the edition.

    === "OpenVidu **COMMUNITY**{ .openvidu-tag .openvidu-community-tag }"

        ```bash
        export OCI_COMPARTMENT_OCID=ocid1.compartment.oc1..<compartment>
        mkdir openvidu && cd openvidu
        ov stack deploy openvidu --cloud oracle --oci-region eu-madrid-1 \
          --certificate-type letsencrypt --mode auto
        ```

        This creates one compute instance running OpenVidu on Docker Compose. Its size is `VM.Standard.E4.Flex`, with 4 OCPUs and 8 GB; `--param instanceType=<type>` changes it.

    === "OpenVidu **PRO**{ .openvidu-tag .openvidu-pro-tag }"

        ```bash
        export OCI_COMPARTMENT_OCID=ocid1.compartment.oc1..<compartment>
        mkdir openvidu && cd openvidu
        ov stack deploy openvidu --cloud oracle --oci-region eu-madrid-1 \
          --edition pro --openvidu-pro-license <your-license> \
          --certificate-type letsencrypt --mode auto
        ```

        This creates one compute instance running OpenVidu PRO on Kubernetes.

        | <div style="width:21em">Option</div> | What it does |
        | --- | --- |
        | `--param instanceType=<type>` | Size of the machine. |
        | `--param clusterApiAllowedCidr=<cidr>` | Who can reach port 6443, which gives full control of the stack. Open to everyone by default: **restrict it in production**. |

=== "Assisted"

    **Run the deploy with `--mode assisted`**; every other flag is as in the Auto tab:

    === "OpenVidu **COMMUNITY**{ .openvidu-tag .openvidu-community-tag }"

        ```bash
        export OCI_COMPARTMENT_OCID=ocid1.compartment.oc1..<compartment>
        mkdir openvidu && cd openvidu
        ov stack deploy openvidu --cloud oracle --oci-region eu-madrid-1 \
          --certificate-type letsencrypt --mode assisted
        ```

    === "OpenVidu **PRO**{ .openvidu-tag .openvidu-pro-tag }"

        ```bash
        export OCI_COMPARTMENT_OCID=ocid1.compartment.oc1..<compartment>
        mkdir openvidu && cd openvidu
        ov stack deploy openvidu --cloud oracle --oci-region eu-madrid-1 \
          --edition pro --openvidu-pro-license <your-license> \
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

- [Administer the stack](admin.md): change a parameter, operate it from another machine, destroy it.
- [Build your app](../../../build-your-app/index.md) against it: it connects with `LIVEKIT_URL`, `LIVEKIT_API_KEY` and `LIVEKIT_API_SECRET` (`ov stack config get livekit-api-key` and `livekit-api-secret` print them).
