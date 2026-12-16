---
title: "Install OpenVidu Elastic on AWS with the CLI"
description: "Create the EC2 machines and deploy OpenVidu Elastic on AWS with one command of the OpenVidu CLI, then operate the stack from its directory."
---

# OpenVidu Elastic installation: AWS

<div class="provider-chip" markdown>

:material-aws:{ .provider-chip-icon } AWS

</div>

--8<-- "self-hosting-cli/common/cli-chip.md"

--8<-- "self-hosting-cli/common/elastic-license-intro.md"

One command creates the machines and installs OpenVidu on them, with **your own `aws` CLI**. You then operate the stack from your own machine with `ov`.

The deployed services are the same as in the [On Premises Elastic installation](../on-premises/install.md).

!!! info
    Recordings and application data go to Amazon S3, so MinIO and its port `9000` are not used, unless you enable the `v2compatibility` module.

=== "Architecture overview"

    This is how the architecture of the deployment looks:

    ![OpenVidu Elastic AWS Architecture](../../../../assets/images/platform/self-hosting/elastic/aws/elastic-architecture-light.svg#only-light){ .round-corners loading=lazy }
    ![OpenVidu Elastic AWS Architecture](../../../../assets/images/platform/self-hosting/elastic/aws/elastic-architecture-dark.svg#only-dark){ .round-corners loading=lazy }

    - The Master Node acts as a Load Balancer, managing the traffic and distributing it among the Media Nodes and deployed services in the Master Node.
    - The Master Node has its own Caddy server acting as a Layer 4 (for TURN with TLS and RTMPS) and Layer 7 (for OpenVidu Dashboard, OpenVidu Meet, etc., APIs) reverse proxy.
    - WebRTC traffic (SRTP/SCTP/STUN/TURN) is routed directly to the Media Nodes.
    - An autoscaling group of Media Nodes is created to scale the number of Media Nodes based on the system load.

## Requirements

--8<-- "self-hosting-cli/aws/ov-requirements.md"

Elastic also needs a **VPC** with public subnets. By default it uses the default VPC of the region.

## Deploy

--8<-- "self-hosting-cli/common/ov-cloud-modes.md"

=== "Auto"

    --8<-- "self-hosting-cli/common/ov-cloud-auto.md"

    The stack lives in its own empty directory. By default it uses the default VPC of the region:

    ```bash
    mkdir openvidu && cd openvidu
    ov stack deploy openvidu --cloud aws --aws-region us-east-1 \
      --edition pro --openvidu-pro-license <your-license> --deployment-type elastic \
      --certificate-type letsencrypt --mode auto
    ```

    To use your own VPC, pass **all three** network parameters (this example reads those of the default VPC):

    ```bash
    mkdir openvidu && cd openvidu
    VPC=$(aws ec2 describe-vpcs --filters Name=is-default,Values=true \
      --query 'Vpcs[0].VpcId' --output text --region us-east-1)
    SUBNETS=$(aws ec2 describe-subnets --filters Name=vpc-id,Values=$VPC Name=default-for-az,Values=true \
      --query 'Subnets[].SubnetId' --output text --region us-east-1 | tr '\t' ,)
    ov stack deploy openvidu --cloud aws --aws-region us-east-1 \
      --edition pro --openvidu-pro-license <your-license> --deployment-type elastic \
      --param OpenViduVPC=$VPC \
      --param OpenViduMasterNodeSubnet=${SUBNETS%%,*} \
      --param OpenViduMediaNodeSubnets=$SUBNETS \
      --certificate-type letsencrypt --mode auto
    ```

    This creates one master node, and media nodes that scale with the load.

    | <div style="width:21em">Option</div> | What it does |
    | --- | --- |
    | `--param MinNumberOfMediaNodes=<n>` | Fewest media nodes. |
    | `--param MaxNumberOfMediaNodes=<n>` | Most media nodes. |
    | `--set infrastructure.mediaNodes.fixedCount=<n>` | Exactly that many media nodes, with no autoscaling. |
    | `--aws-cluster-api-cidr <cidr>` | Who can reach port 6443, which gives full control of the stack. Open to everyone by default: **restrict it in production**. |

    To change the count later, see [Scale the media nodes](admin.md#scale-the-media-nodes).

=== "Assisted"

    **Run the deploy with `--mode assisted`**; every other flag is as in the Auto tab:

    ```bash
    mkdir openvidu && cd openvidu
    ov stack deploy openvidu --cloud aws --aws-region us-east-1 \
      --edition pro --openvidu-pro-license <your-license> --deployment-type elastic \
      --certificate-type letsencrypt --mode assisted
    ```

    --8<-- "self-hosting-cli/aws/ov-assisted.md"

## Use your own domain

--8<-- "self-hosting-cli/aws/ov-domain.md"

## What the deploy runs

--8<-- "self-hosting-cli/aws/ov-deploy-plan.md"

## What the deploy creates

--8<-- "self-hosting-cli/aws/ov-resources.md"

## Access OpenVidu

--8<-- "self-hosting-cli/aws/ov-access.md"

## Troubleshooting

--8<-- "self-hosting-cli/aws/troubleshooting.md"

## Next steps

- [Administer the stack](admin.md): scale the media nodes, change its configuration and destroy it.
- [Build your app](../../../build-your-app/index.md) against it, or follow a [tutorial](../../../tutorials/application-server/index.md): it connects with `LIVEKIT_URL`, `LIVEKIT_API_KEY` and `LIVEKIT_API_SECRET` (`ov stack config get livekit-api-key` and `livekit-api-secret` print them).
