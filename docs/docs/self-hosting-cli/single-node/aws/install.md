---
title: "Install OpenVidu Single Node on AWS with the CLI"
description: "Create the EC2 machine and deploy OpenVidu Single Node COMMUNITY or PRO on AWS with one command of the OpenVidu CLI, then operate the stack."
---

# OpenVidu Single Node installation: AWS

<div class="provider-chip" markdown>

:material-aws:{ .provider-chip-icon } AWS

</div>

--8<-- "self-hosting-cli/common/cli-chip.md"

Deploy OpenVidu on AWS with one command. `ov` creates the machine in your account with your own `aws` CLI, the machine installs OpenVidu, and `ov` waits until it is ready. You get the same services as with the [deployment with scripts](../../../self-hosting/single-node/aws/install.md), and you operate the stack from your own machine.

--8<-- "self-hosting-cli/common/single-node-pro-license-intro.md"

=== "Architecture overview"

    This is what the deployment architecture looks like:

    ![OpenVidu Single Node AWS Architecture](../../../../assets/images/platform/self-hosting/single-node/aws/single-node-architecture-light.svg#only-light){ .round-corners loading=lazy }
    ![OpenVidu Single Node AWS Architecture](../../../../assets/images/platform/self-hosting/single-node/aws/single-node-architecture-dark.svg#only-dark){ .round-corners loading=lazy }

## Requirements

--8<-- "self-hosting-cli/aws/ov-requirements.md"

## Deploy

--8<-- "self-hosting-cli/common/ov-cloud-modes.md"

--8<-- "self-hosting-cli/common/ov-cloud-auto.md"

This deploys OpenVidu on one EC2 instance in `us-east-1`, with an `sslip.io` name and a Let's Encrypt certificate. Run it from the directory where you want to keep the stack: it creates `./my-stack`, from where you operate the stack.

=== "OpenVidu **COMMUNITY**{ .openvidu-tag .openvidu-community-tag }"

    ```console
    $ ov stack deploy my-stack --cloud aws --aws-region us-east-1 \
        --certificate-type letsencrypt --mode auto
    ── PLAN · nothing below has run ───────────────────────────────────────
    This is what ov does in your AWS account (region us-east-1); --debug shows every command:
    …
    ── end of plan ────────────────────────────────────────────────────────

    Run these in your account? Only yes or y goes ahead [y/N]: yes
    …
    ✔ OpenVidu Community (single node) is up on AWS
      URL:          https://openvidu-u37yic-18-101-34-223.sslip.io/
      credentials:  aws secretsmanager get-secret-value --secret-id openvidu-us-east-1-openvidu-my-stack --query SecretString --output text --region us-east-1
      SSH:          ubuntu@18.101.34.223 (key .openvidu/aws/openvidu-my-stack-key.pem)
    ```

    OpenVidu runs on Docker Compose.

=== "OpenVidu **PRO**{ .openvidu-tag .openvidu-pro-tag }"

    ```console
    $ ov stack deploy my-stack --cloud aws --aws-region us-east-1 \
        --edition pro --openvidu-pro-license <your-license> \
        --certificate-type letsencrypt --mode auto
    …
    ✔ OpenVidu Pro (single node) is up on AWS
      URL:          https://openvidu-geepav-89-60-28-34.sslip.io/
      credentials:  aws secretsmanager get-secret-value --secret-id openvidu-us-east-1-openvidu-my-stack --query SecretString --output text --region us-east-1
    ```

    OpenVidu PRO runs on Kubernetes. Its services keep starting for a few minutes after the deploy. This waits for them:

    ```bash
    cd my-stack
    ov stack status --wait --wait-timeout 15m
    ```

    `--aws-cluster-api-cidr <cidr>` chooses who can reach port 6443, which gives full control of the stack. It is open to everyone by default: **restrict it in production**.

### Use your own domain { #use-your-own-domain }

--8<-- "self-hosting-cli/aws/ov-domain.md"

### Assisted mode { #assisted-mode }

Run the same command with `--mode assisted` instead of `--mode auto`:

```bash
ov stack deploy my-stack --cloud aws --aws-region us-east-1 \
  --certificate-type letsencrypt --mode assisted
```

--8<-- "self-hosting-cli/aws/ov-assisted.md"

### What the deploy creates { #what-the-deploy-creates }

--8<-- "self-hosting-cli/aws/ov-deploy-plan.md"

--8<-- "self-hosting-cli/aws/ov-resources.md"

## Configure your application { #configure-your-application }

--8<-- "self-hosting-cli/aws/ov-access.md"

## Operate the stack { #operate-the-stack }

--8<-- "self-hosting-cli/common/ov-cloud-operate.md"

### Administer the stack

[Administration](admin.md) covers what is particular to AWS: changing the size of the machine, operating the stack from another machine, and destroying it.

Run these commands from the stack's directory. For everything else, see [Operate a stack](../../operations.md).

## Troubleshooting

--8<-- "self-hosting-cli/aws/troubleshooting.md"
