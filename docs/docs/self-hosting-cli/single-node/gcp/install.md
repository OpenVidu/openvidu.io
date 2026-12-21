---
title: "Install OpenVidu Single Node on Google Cloud with the CLI"
description: "Deploy OpenVidu Single Node COMMUNITY or PRO on Google Cloud with one OpenVidu CLI command, then operate it from the directory that deployed it."
---

# OpenVidu Single Node installation: Google Cloud Platform

<div class="provider-chip" markdown>

:material-google-cloud:{ .provider-chip-icon } Google Cloud Platform

</div>

--8<-- "self-hosting-cli/common/cli-chip.md"

Deploy OpenVidu on Google Cloud with one command. `ov` creates the machine in your project with your own `gcloud` credentials and Terraform, the machine installs OpenVidu, and `ov` waits until it is ready. You get the same services as with the [deployment with scripts](../../../self-hosting/single-node/gcp/install.md), and you operate the stack from your own machine.

--8<-- "self-hosting-cli/common/single-node-pro-license-intro.md"

=== "Architecture overview"

    This is what the deployment architecture looks like:

    ![OpenVidu Single Node Google Cloud Platform Architecture](../../../../assets/images/platform/self-hosting/single-node/gcp/single-node-architecture-light.svg#only-light){ .round-corners loading=lazy }
    ![OpenVidu Single Node Google Cloud Platform Architecture](../../../../assets/images/platform/self-hosting/single-node/gcp/single-node-architecture-dark.svg#only-dark){ .round-corners loading=lazy }

## Requirements { #requirements }

--8<-- "self-hosting-cli/gcp/ov-requirements.md"

## Deploy { #deploy }

--8<-- "self-hosting-cli/common/ov-cloud-modes.md"

--8<-- "self-hosting-cli/common/ov-cloud-auto.md"

This deploys OpenVidu on one Compute Engine instance in the project `my-project`, with an `sslip.io` name and a Let's Encrypt certificate. Run it from the directory where you want to keep the stack: it creates `./my-stack`, from where you operate the stack.

=== "OpenVidu **COMMUNITY**{ .openvidu-tag .openvidu-community-tag }"

    ```console
    $ ov stack deploy my-stack --cloud gcp --gcp-project my-project \
        --certificate-type letsencrypt --mode auto
    ── PLAN · nothing below has run ───────────────────────────────────────
    This is what ov does in your Google Cloud project my-project (region europe-west2, zone europe-west2-b); --debug shows every command:
    …
    ── end of plan ────────────────────────────────────────────────────────

    Run these in your account? Only yes or y goes ahead [y/N]: yes
    …
    ✔ OpenVidu Community (single node) is up on Google Cloud
      URL:          https://openvidu-ntggd6-34-13-5-124.sslip.io/
      credentials:  gcloud secrets versions access latest --secret=openvidu-my-stack-OPENVIDU_URL --project=my-project  (every secret starts with openvidu-my-stack-)
      SSH:          ubuntu@34.13.5.124 (key .openvidu/gcp/openvidu-my-stack-key.pem)
    ```

    OpenVidu runs on Docker Compose.

=== "OpenVidu **PRO**{ .openvidu-tag .openvidu-pro-tag }"

    ```console
    $ ov stack deploy my-stack --cloud gcp --gcp-project my-project \
        --edition pro --openvidu-pro-license <your-license> \
        --certificate-type letsencrypt --mode auto
    …
    ✔ OpenVidu Pro (single node) is up on Google Cloud
      URL:          https://openvidu-eos260-35-234-130-186.sslip.io/
      credentials:  gcloud secrets versions access latest --secret=openvidu-my-stack-OPENVIDU_URL --project=my-project  (every secret starts with openvidu-my-stack-)
    ```

    OpenVidu PRO runs on Kubernetes. Its services keep starting for a few minutes after the deploy. This waits for them:

    ```bash
    cd my-stack
    ov stack status --wait --wait-timeout 15m
    ```

    `--param clusterApiAllowedCidr=<cidr>` chooses who can reach port 6443, which gives full control of the stack. It is open to everyone by default: **restrict it in production**.

### Use your own domain { #use-your-own-domain }

--8<-- "self-hosting-cli/gcp/ov-domain.md"

### Assisted mode { #assisted-mode }

Run the same command with `--mode assisted` instead of `--mode auto`:

```bash
ov stack deploy my-stack --cloud gcp --gcp-project my-project \
  --certificate-type letsencrypt --mode assisted
```

--8<-- "self-hosting-cli/gcp/ov-assisted.md"

### What the deploy creates { #what-the-deploy-creates }

--8<-- "self-hosting-cli/gcp/ov-deploy-plan.md"

--8<-- "self-hosting-cli/gcp/ov-resources.md"

## Configure your application { #configure-your-application }

--8<-- "self-hosting-cli/gcp/ov-access.md"

## Operate the stack { #operate-the-stack }

--8<-- "self-hosting-cli/common/ov-cloud-operate.md"

### Administer the stack

[Administration](admin.md) covers what is particular to Google Cloud: changing the size of the machine, operating the stack from another machine, and destroying it.

Run these commands from the stack's directory. For everything else, see [Operate a stack](../../operations.md).

## Troubleshooting { #troubleshooting }

--8<-- "self-hosting-cli/gcp/troubleshooting.md"
