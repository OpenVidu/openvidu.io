---
title: "Install OpenVidu Single Node on Azure with the CLI"
description: "Deploy OpenVidu Single Node COMMUNITY or PRO on Azure with one command of the OpenVidu CLI, then operate and destroy the stack from its directory."
---

# OpenVidu Single Node installation: Azure

<div class="provider-chip" markdown>

:material-microsoft-azure:{ .provider-chip-icon } Azure

</div>

--8<-- "self-hosting-cli/common/cli-chip.md"

One command creates the machine and installs OpenVidu on it, with **your own `az` CLI**. You then operate the stack from your own machine with `ov`.

The deployed services are the same as in the [On Premises Single Node installation](../on-premises/install.md).

--8<-- "self-hosting-cli/common/single-node-pro-license-intro.md"

=== "Architecture overview"

    This is what the deployment architecture looks like:

    ![OpenVidu Single Node Azure Architecture](../../../../assets/images/platform/self-hosting/single-node/azure/single-node-architecture-light.svg#only-light){ .round-corners loading=lazy }
    ![OpenVidu Single Node Azure Architecture](../../../../assets/images/platform/self-hosting/single-node/azure/single-node-architecture-dark.svg#only-dark){ .round-corners loading=lazy }

## Requirements

--8<-- "self-hosting-cli/azure/ov-requirements.md"

## Deploy

--8<-- "self-hosting-cli/common/ov-cloud-modes.md"

=== "Auto"

    --8<-- "self-hosting-cli/common/ov-cloud-auto.md"

    Each stack lives in its own empty directory. Choose the edition.

    === "OpenVidu **COMMUNITY**{ .openvidu-tag .openvidu-community-tag }"

        ```bash
        mkdir openvidu && cd openvidu
        ov stack deploy openvidu --cloud azure --azure-location northeurope \
          --certificate-type letsencrypt --mode auto
        ```

        This creates one virtual machine running OpenVidu on Docker Compose. Its size is `Standard_D4s_v3`; `--param instanceType=<type>` changes it.

    === "OpenVidu **PRO**{ .openvidu-tag .openvidu-pro-tag }"

        ```bash
        mkdir openvidu && cd openvidu
        ov stack deploy openvidu --cloud azure --azure-location northeurope \
          --edition pro --openvidu-pro-license <your-license> \
          --certificate-type letsencrypt --mode auto
        ```

        This creates one virtual machine running OpenVidu PRO on Kubernetes.

        | <div style="width:21em">Option</div> | What it does |
        | --- | --- |
        | `--param instanceType=<type>` | Size of the machine. |
        | `--param clusterApiAllowedCidr=<cidr>` | Who can reach port 6443, which gives full control of the stack. Open to everyone by default: **restrict it in production**. |

=== "Assisted"

    **Run the deploy with `--mode assisted`**; every other flag is as in the Auto tab:

    === "OpenVidu **COMMUNITY**{ .openvidu-tag .openvidu-community-tag }"

        ```bash
        mkdir openvidu && cd openvidu
        ov stack deploy openvidu --cloud azure --azure-location northeurope \
          --certificate-type letsencrypt --mode assisted
        ```

    === "OpenVidu **PRO**{ .openvidu-tag .openvidu-pro-tag }"

        ```bash
        mkdir openvidu && cd openvidu
        ov stack deploy openvidu --cloud azure --azure-location northeurope \
          --edition pro --openvidu-pro-license <your-license> \
          --certificate-type letsencrypt --mode assisted
        ```

    --8<-- "self-hosting-cli/azure/ov-assisted.md"

## Use your own domain

--8<-- "self-hosting-cli/azure/ov-domain.md"

## What the deploy runs

--8<-- "self-hosting-cli/azure/ov-deploy-plan.md"

## What the deploy creates

--8<-- "self-hosting-cli/azure/ov-resources.md"

## Access OpenVidu { #access-openvidu }

<span id="check-deployment-outputs-in-the-instance"></span>

--8<-- "self-hosting-cli/azure/ov-access.md"

## Troubleshooting

--8<-- "self-hosting-cli/azure/troubleshooting.md"

## Next steps

- [Administer the deployment](admin.md): change a parameter, operate it from another machine, destroy it.
- [Build your app](../../../build-your-app/index.md) against it, or follow a [tutorial](../../../tutorials/application-server/index.md): it connects with `LIVEKIT_URL`, `LIVEKIT_API_KEY` and `LIVEKIT_API_SECRET` (`ov stack config get livekit-api-key` and `livekit-api-secret` print them).
