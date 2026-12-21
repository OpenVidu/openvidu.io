---
title: "Install OpenVidu Single Node on DigitalOcean with the CLI"
description: "Deploy OpenVidu Single Node COMMUNITY or PRO on DigitalOcean with one command of the OpenVidu CLI, then operate and destroy the stack."
---

# OpenVidu Single Node installation: DigitalOcean

<div class="provider-chip" markdown>

:material-digital-ocean:{ .provider-chip-icon } DigitalOcean

</div>

--8<-- "self-hosting-cli/common/cli-chip.md"

Deploy OpenVidu on DigitalOcean with one command. `ov` creates the Droplet in your account with your own cloud tools and credentials, the Droplet installs OpenVidu, and `ov` waits until it is ready. You get everything the [deployment with scripts](../../../self-hosting/single-node/digitalocean/install.md) gives you, and you operate the stack from your own machine.

--8<-- "self-hosting-cli/common/single-node-pro-license-intro.md"

=== "Architecture overview"

    This is what the deployment architecture looks like:

    ![OpenVidu Single Node DigitalOcean Architecture](../../../../assets/images/platform/self-hosting/single-node/digitalocean/single-node-architecture-light.svg#only-light){ .round-corners loading=lazy }
    ![OpenVidu Single Node DigitalOcean Architecture](../../../../assets/images/platform/self-hosting/single-node/digitalocean/single-node-architecture-dark.svg#only-dark){ .round-corners loading=lazy }

## Requirements

--8<-- "self-hosting-cli/digitalocean/ov-requirements.md"

## Deploy

--8<-- "self-hosting-cli/common/ov-cloud-modes.md"

--8<-- "self-hosting-cli/common/ov-cloud-auto.md"

Give `ov` your API token and Spaces keys:

```bash
export DIGITALOCEAN_TOKEN=<token>
export SPACES_ACCESS_KEY_ID=<key> SPACES_SECRET_ACCESS_KEY=<secret>
```

This deploys OpenVidu on one Droplet in `ams3`, with an `sslip.io` name and a Let's Encrypt certificate. Run it from the directory where you want to keep the stack: it creates `./my-stack`, from where you operate the stack.

=== "OpenVidu **COMMUNITY**{ .openvidu-tag .openvidu-community-tag }"

    ```console
    $ ov stack deploy my-stack --cloud digitalocean \
        --certificate-type letsencrypt --mode auto
    …
       ✓ Create the machines on DigitalOcean
    …
       ✓ Wait for the machines to deploy OpenVidu
    …
       ✓ Register the stack

    ✔ OpenVidu Community (single node) is up on DigitalOcean
      URL:          https://openvidu-324jl8-203-0-113-10.sslip.io/
    ```

=== "OpenVidu **PRO**{ .openvidu-tag .openvidu-pro-tag }"

    ```console
    $ ov stack deploy my-stack --cloud digitalocean \
        --edition pro --openvidu-pro-license <your-license> \
        --certificate-type letsencrypt --mode auto
    …
       ✓ Create the machines on DigitalOcean
    …
       ✓ Wait for the machines to deploy OpenVidu
    …
       ✓ Register the stack

    ✔ OpenVidu Pro (single node) is up on DigitalOcean
      URL:          https://openvidu-wakvlb-203-0-113-20.sslip.io/
    ```

    Its services keep starting for a few minutes after the deploy. This waits for them:

    ```bash
    cd my-stack
    ov stack status --wait --wait-timeout 10m
    ```

    `--param clusterApiAllowedCidr=<cidr>` chooses who can reach port 6443, which gives full control of the stack. It is open to everyone by default: **restrict it in production**.

### Use your own domain { #use-your-own-domain }

--8<-- "self-hosting-cli/digitalocean/ov-domain.md"

### Assisted mode { #assisted-mode }

Run the same command with `--mode assisted` instead of `--mode auto`:

```bash
ov stack deploy my-stack --cloud digitalocean \
  --certificate-type letsencrypt --mode assisted
```

--8<-- "self-hosting-cli/digitalocean/ov-assisted.md"

### What the deploy creates { #what-the-deploy-creates }

--8<-- "self-hosting-cli/digitalocean/ov-deploy-plan.md"

--8<-- "self-hosting-cli/digitalocean/ov-resources.md"

## Configure your application { #configure-your-application }

--8<-- "self-hosting-cli/digitalocean/ov-access.md"

## Operate the stack { #operate-the-stack }

--8<-- "self-hosting-cli/common/ov-cloud-operate.md"

### Administer the stack

[Administration](admin.md) covers what is particular to DigitalOcean: changing the size of the Droplet, operating the stack from another machine, and destroying it.

Run these commands from the stack's directory. For everything else, see [Operate a stack](../../operations.md).

## Troubleshooting

--8<-- "self-hosting-cli/digitalocean/troubleshooting.md"
