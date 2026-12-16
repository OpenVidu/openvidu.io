---
title: "Install OpenVidu Single Node on AWS with the CLI"
description: "Create the EC2 machine and deploy OpenVidu Single Node COMMUNITY or PRO on AWS with one command of the OpenVidu CLI, then operate the stack."
---

# OpenVidu Single Node installation: AWS

<div class="provider-chip" markdown>

:material-aws:{ .provider-chip-icon } AWS

</div>

--8<-- "self-hosting-cli/common/cli-chip.md"

One command creates the machine and installs OpenVidu on it, with **your own `aws` CLI**. You then operate the stack from your own machine with `ov`.

The deployed services are the same as in the [On Premises Single Node installation](../on-premises/install.md).

--8<-- "self-hosting-cli/common/single-node-pro-license-intro.md"

=== "Architecture overview"

    This is what the deployment architecture looks like:

    ![OpenVidu Single Node AWS Architecture](../../../../assets/images/platform/self-hosting/single-node/aws/single-node-architecture-light.svg#only-light){ .round-corners loading=lazy }
    ![OpenVidu Single Node AWS Architecture](../../../../assets/images/platform/self-hosting/single-node/aws/single-node-architecture-dark.svg#only-dark){ .round-corners loading=lazy }

## Requirements

--8<-- "self-hosting-cli/aws/ov-requirements.md"

## Deploy

--8<-- "self-hosting-cli/common/ov-cloud-modes.md"

=== "Auto"

    --8<-- "self-hosting-cli/common/ov-cloud-auto.md"

    Each stack lives in its own empty directory. Choose the edition.

    === "OpenVidu **COMMUNITY**{ .openvidu-tag .openvidu-community-tag }"

        ```bash
        mkdir openvidu && cd openvidu
        ov stack deploy openvidu --cloud aws --aws-region us-east-1 \
          --certificate-type letsencrypt --mode auto
        ```

        This creates one EC2 instance running OpenVidu on Docker Compose. Its size is `c6a.xlarge`; `--aws-instance-type <type>` changes it.

    === "OpenVidu **PRO**{ .openvidu-tag .openvidu-pro-tag }"

        ```bash
        mkdir openvidu && cd openvidu
        ov stack deploy openvidu --cloud aws --aws-region us-east-1 \
          --edition pro --openvidu-pro-license <your-license> \
          --certificate-type letsencrypt --mode auto
        ```

        This creates one EC2 instance running OpenVidu PRO on Kubernetes.

        | <div style="width:21em">Option</div> | What it does |
        | --- | --- |
        | `--aws-instance-type <type>` | Size of the machine. |
        | `--aws-cluster-api-cidr <cidr>` | Who can reach port 6443, which gives full control of the stack. Open to everyone by default: **restrict it in production**. |

=== "Assisted"

    **Run the deploy with `--mode assisted`**; every other flag is as in the Auto tab:

    === "OpenVidu **COMMUNITY**{ .openvidu-tag .openvidu-community-tag }"

        ```bash
        mkdir openvidu && cd openvidu
        ov stack deploy openvidu --cloud aws --aws-region us-east-1 \
          --certificate-type letsencrypt --mode assisted
        ```

    === "OpenVidu **PRO**{ .openvidu-tag .openvidu-pro-tag }"

        ```bash
        mkdir openvidu && cd openvidu
        ov stack deploy openvidu --cloud aws --aws-region us-east-1 \
          --edition pro --openvidu-pro-license <your-license> \
          --certificate-type letsencrypt --mode assisted
        ```

    --8<-- "self-hosting-cli/aws/ov-assisted.md"

## Use your own domain

--8<-- "self-hosting-cli/aws/ov-domain.md"

## What the deploy runs

--8<-- "self-hosting-cli/aws/ov-deploy-plan.md"

## What the deploy creates

--8<-- "self-hosting-cli/aws/ov-resources.md"

## Access OpenVidu { #access-openvidu }

--8<-- "self-hosting-cli/aws/ov-access.md"

## Troubleshooting

--8<-- "self-hosting-cli/aws/troubleshooting.md"

## Next steps

- [Administer the stack](admin.md): change its configuration, back up its data and destroy it.
- [Build your app](../../../build-your-app/index.md) against it, or follow a [tutorial](../../../tutorials/application-server/index.md): it connects with `LIVEKIT_URL`, `LIVEKIT_API_KEY` and `LIVEKIT_API_SECRET` (`ov stack config get livekit-api-key` and `livekit-api-secret` print them).
