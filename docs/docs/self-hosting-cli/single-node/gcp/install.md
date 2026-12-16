---
title: "Install OpenVidu Single Node on Google Cloud with the CLI"
description: "Deploy OpenVidu Single Node COMMUNITY or PRO on Google Cloud with one OpenVidu CLI command, then operate it from the directory that deployed it."
---

# OpenVidu Single Node installation: Google Cloud Platform

<div class="provider-chip" markdown>

:material-google-cloud:{ .provider-chip-icon } Google Cloud Platform

</div>

--8<-- "self-hosting-cli/common/cli-chip.md"

One command creates the machine and installs OpenVidu on it, with **your own `terraform` and `gcloud` credentials**. You then operate the stack from your own machine with `ov`.

--8<-- "self-hosting-cli/common/single-node-pro-license-intro.md"

=== "Architecture overview"

    This is what the deployment architecture looks like:

    ![OpenVidu Single Node Google Cloud Platform Architecture](../../../../assets/images/platform/self-hosting/single-node/gcp/single-node-architecture-light.svg#only-light){ .round-corners loading=lazy }
    ![OpenVidu Single Node Google Cloud Platform Architecture](../../../../assets/images/platform/self-hosting/single-node/gcp/single-node-architecture-dark.svg#only-dark){ .round-corners loading=lazy }

## Requirements { #requirements }

--8<-- "self-hosting-cli/gcp/ov-requirements.md"

## Deploy { #deploy }

--8<-- "self-hosting-cli/common/ov-cloud-modes.md"

=== "Auto"

    --8<-- "self-hosting-cli/common/ov-cloud-auto.md"

    Each stack lives in its own empty directory. Choose the edition.

    === "OpenVidu **COMMUNITY**{ .openvidu-tag .openvidu-community-tag }"

        ```bash
        mkdir openvidu && cd openvidu
        ov stack deploy openvidu --cloud gcp --gcp-project my-project \
          --certificate-type letsencrypt --mode auto
        ```

        This creates one Compute Engine instance running OpenVidu on Docker Compose. Its size is `e2-standard-4`; `--param instanceType=<type>` changes it.

    === "OpenVidu **PRO**{ .openvidu-tag .openvidu-pro-tag }"

        ```bash
        mkdir openvidu && cd openvidu
        ov stack deploy openvidu --cloud gcp --gcp-project my-project \
          --edition pro --openvidu-pro-license <your-license> \
          --certificate-type letsencrypt --mode auto
        ```

        This creates one Compute Engine instance running OpenVidu PRO on Kubernetes.

        | <div style="width:21em">Option</div> | What it does |
        | --- | --- |
        | `--param instanceType=<type>` | Size of the machine. |
        | `--param clusterApiAllowedCidr=<cidr>` | Who can reach port 6443, which gives full control of the stack. Open to everyone by default: **restrict it in production**. |

=== "Assisted"

    **Run the deploy with `--mode assisted`**; every other flag is as in the Auto tab:

    === "OpenVidu **COMMUNITY**{ .openvidu-tag .openvidu-community-tag }"

        ```bash
        mkdir openvidu && cd openvidu
        ov stack deploy openvidu --cloud gcp --gcp-project my-project \
          --certificate-type letsencrypt --mode assisted
        ```

    === "OpenVidu **PRO**{ .openvidu-tag .openvidu-pro-tag }"

        ```bash
        mkdir openvidu && cd openvidu
        ov stack deploy openvidu --cloud gcp --gcp-project my-project \
          --edition pro --openvidu-pro-license <your-license> \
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

- [Administer the stack](admin.md): change a parameter, operate it from another machine and destroy it.
- [Build your app](../../../build-your-app/index.md) against it, or follow a [tutorial](../../../tutorials/application-server/index.md): it connects with `LIVEKIT_URL`, `LIVEKIT_API_KEY` and `LIVEKIT_API_SECRET` (`ov stack config get livekit-api-key` and `livekit-api-secret` print them).
