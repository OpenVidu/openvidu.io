---
title: "Install OpenVidu High Availability on AWS with the CLI"
description: "Create the EC2 machines and deploy OpenVidu High Availability on AWS with one command of the OpenVidu CLI, then operate the stack from its directory."
---

# OpenVidu High Availability installation: AWS

<div class="provider-chip" markdown>

:material-aws:{ .provider-chip-icon } AWS

</div>

--8<-- "self-hosting-cli/common/cli-chip.md"

--8<-- "self-hosting-cli/common/ha-license-intro.md"

One command creates the machines and installs OpenVidu on them, with **your own `aws` CLI**. You then operate the stack from your own machine with `ov`.

The deployed services are the same as in the [On Premises High Availability installation](../on-premises/install.md).

=== "Architecture overview"

    ![OpenVidu High Availability AWS Architecture: all nodes in public subnets](../../../../assets/images/platform/self-hosting/ha/aws/ha-network-public-light.svg#only-light){ .round-corners loading=lazy }
    ![OpenVidu High Availability AWS Architecture: all nodes in public subnets](../../../../assets/images/platform/self-hosting/ha/aws/ha-network-public-dark.svg#only-dark){ .round-corners loading=lazy }

    - Four master nodes run behind a Network Load Balancer that terminates TLS with your ACM certificate and distributes HTTPS traffic to them.
    - An autoscaling group of Media Nodes is created to scale the number of Media Nodes based on the system load.
    - WebRTC traffic (SRTP/SCTP/STUN/TURN) is routed directly to the Media Nodes over UDP, the lowest latency and the best quality.
    - Clients that cannot use UDP relay their media with TURN over TLS on your domain, through the load balancer and the master nodes.

## Requirements

--8<-- "self-hosting-cli/aws/ov-requirements.md"

High Availability also needs three things of your own:

- A **domain**. If it is in a Route 53 hosted zone of your account, the deploy creates its DNS record.
- An **ACM certificate** for it, in the same region. With the domain in Route 53 the deploy requests it; otherwise, see [Create and configure an AWS certificate](../../how-to-guides/create-configure-AWS-certificate.md).
- A **VPC with three or more subnets in different availability zones**. The default VPC of a region usually has them.

## Deploy

--8<-- "self-hosting-cli/common/ov-cloud-modes.md"

=== "Auto"

    --8<-- "self-hosting-cli/common/ov-cloud-auto.md"

    The stack lives in its own empty directory. With the domain in a Route 53 hosted zone of your account, the deploy also creates the DNS record and the ACM certificate:

    ```bash
    mkdir openvidu && cd openvidu
    ov stack deploy openvidu --cloud aws --aws-region us-east-1 \
      --edition pro --openvidu-pro-license <your-license> --deployment-type ha \
      --domain-name openvidu.example.com --mode auto
    ```

    It uses the default VPC of the region. To use your own, pass the VPC and its subnets (this example reads those of the default VPC):

    ```bash
    mkdir openvidu && cd openvidu
    VPC=$(aws ec2 describe-vpcs --filters Name=is-default,Values=true \
      --query 'Vpcs[0].VpcId' --output text --region us-east-1)
    SUBNETS=$(aws ec2 describe-subnets --filters Name=vpc-id,Values=$VPC Name=default-for-az,Values=true \
      --query 'Subnets[].SubnetId' --output text --region us-east-1 | tr '\t' ,)
    ov stack deploy openvidu --cloud aws --aws-region us-east-1 \
      --edition pro --openvidu-pro-license <your-license> --deployment-type ha \
      --domain-name openvidu.example.com \
      --param OpenViduVPC=$VPC \
      --param OpenViduMasterNodeSubnets=$SUBNETS \
      --param OpenViduMediaNodeSubnets=$SUBNETS \
      --mode auto
    ```

    This creates four master nodes behind a load balancer, and media nodes that scale with the load. TLS ends at the load balancer, with the ACM certificate, so `--certificate-type` does not apply.

    | <div style="width:21em">Option</div> | What it does |
    | --- | --- |
    | `--param MinNumberOfMediaNodes=<n>` | Fewest media nodes. |
    | `--param MaxNumberOfMediaNodes=<n>` | Most media nodes. |
    | `--aws-cluster-api-cidr <cidr>` | Who can reach port 6443, which gives full control of the stack. Open to everyone by default: **restrict it in production**. |
    | `--turn-domain-name <domain>` | Serves TURN over TLS on a domain and load balancer of its own. |
    | `--param TurnCertificateARN=<arn>` | Certificate of that TURN domain, when you bring it. |

    To change the count later, see [Scale the media nodes](admin.md#scale-the-media-nodes).

    **If your domain is not in Route 53**, pass its certificate with `--param OpenViduCertificateARN=<arn>`, and create a CNAME from the domain to the load balancer as soon as the deploy prints it. To read the load balancer's name again:

    ```bash
    aws cloudformation describe-stacks --stack-name openvidu-openvidu --region us-east-1 \
      --query "Stacks[0].Outputs[?OutputKey=='NLBDNS'].OutputValue" --output text
    ```

    Then wait until every node and service is ready:

    ```bash
    ov stack status --wait --wait-timeout 20m
    ```

=== "Assisted"

    **Run the deploy with `--mode assisted`**; every other flag is as in the Auto tab:

    ```bash
    mkdir openvidu && cd openvidu
    ov stack deploy openvidu --cloud aws --aws-region us-east-1 \
      --edition pro --openvidu-pro-license <your-license> --deployment-type ha \
      --domain-name openvidu.example.com --mode assisted
    ```

    --8<-- "self-hosting-cli/aws/ov-assisted.md"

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
