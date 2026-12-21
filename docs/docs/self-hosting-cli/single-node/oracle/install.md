---
title: "Install OpenVidu Single Node on Oracle Cloud with the CLI"
description: "Create the machine and deploy OpenVidu Single Node Community or PRO on Oracle Cloud with one command of the OpenVidu CLI, then operate it."
---

# OpenVidu Single Node installation: Oracle Cloud Infrastructure

--8<-- "self-hosting-cli/oracle/provider-chip.md"

--8<-- "self-hosting-cli/common/cli-chip.md"

Deploy OpenVidu on Oracle Cloud with one command. `ov` creates the machine in your tenancy with your own cloud tools and credentials, the machine installs OpenVidu, and `ov` waits until it is ready. You get everything the [deployment with scripts](../../../self-hosting/single-node/oracle/install.md) gives you, and you operate the stack from your own machine.

--8<-- "self-hosting-cli/common/single-node-pro-license-intro.md"

=== "Architecture overview"

    ![OpenVidu Single Node Oracle Cloud Infrastructure Architecture](../../../../assets/images/platform/self-hosting/single-node/oracle/single-node-architecture-light.svg#only-light){ .round-corners loading=lazy }
    ![OpenVidu Single Node Oracle Cloud Infrastructure Architecture](../../../../assets/images/platform/self-hosting/single-node/oracle/single-node-architecture-dark.svg#only-dark){ .round-corners loading=lazy }

## Requirements { #requirements }

--8<-- "self-hosting-cli/oracle/ov-requirements.md"

## Deploy { #deploy }

--8<-- "self-hosting-cli/common/ov-cloud-modes.md"

--8<-- "self-hosting-cli/common/ov-cloud-auto.md"

Give `ov` the compartment to deploy in:

```bash
export OCI_COMPARTMENT_OCID=ocid1.compartment.oc1..<compartment>
```

This deploys OpenVidu on one compute instance in `eu-madrid-1`, with an `sslip.io` name and a Let's Encrypt certificate. Run it from the directory where you want to keep the stack: it creates `./my-stack`, from where you operate the stack.

=== "OpenVidu **COMMUNITY**{ .openvidu-tag .openvidu-community-tag }"

    ```console
    $ ov stack deploy my-stack --cloud oracle --oci-region eu-madrid-1 \
        --certificate-type letsencrypt --mode auto
    …
       ✓ Create the machines on Oracle Cloud
    …
       ✓ Wait for the machines to deploy OpenVidu
    …
       ✓ Register the stack

    ✔ OpenVidu Community (single node) is up on Oracle Cloud
      URL:          https://openvidu-u57z2l-203-0-113-10.sslip.io/
    ```

=== "OpenVidu **PRO**{ .openvidu-tag .openvidu-pro-tag }"

    ```console
    $ ov stack deploy my-stack --cloud oracle --oci-region eu-madrid-1 \
        --edition pro --openvidu-pro-license <your-license> \
        --certificate-type letsencrypt --mode auto
    …
       ✓ Create the machines on Oracle Cloud
    …
       ✓ Wait for the machines to deploy OpenVidu
    …
       ✓ Register the stack

    ✔ OpenVidu Pro (single node) is up on Oracle Cloud
      URL:          https://openvidu-9ox1vk-203-0-113-20.sslip.io/
    ```

    Its services keep starting for a few minutes after the deploy. This waits for them:

    ```bash
    cd my-stack
    ov stack status --wait --wait-timeout 10m
    ```

    `--param clusterApiAllowedCidr=<cidr>` chooses who can reach port 6443, which gives full control of the stack. It is open to everyone by default: **restrict it in production**.

### Use your own domain { #use-your-own-domain }

--8<-- "self-hosting-cli/oracle/ov-domain.md"

### Assisted mode { #assisted-mode }

Run the same command with `--mode assisted` instead of `--mode auto`:

```bash
ov stack deploy my-stack --cloud oracle --oci-region eu-madrid-1 \
  --certificate-type letsencrypt --mode assisted
```

--8<-- "self-hosting-cli/oracle/ov-assisted.md"

### What the deploy creates { #what-the-deploy-creates }

--8<-- "self-hosting-cli/oracle/ov-deploy-plan.md"

--8<-- "self-hosting-cli/oracle/ov-resources.md"

## Configure your application { #configure-your-application }

--8<-- "self-hosting-cli/oracle/ov-access.md"

## Operate the stack { #operate-the-stack }

--8<-- "self-hosting-cli/common/ov-cloud-operate.md"

### Administer the stack { #administer-the-stack }

[Administration](admin.md) covers what is particular to Oracle Cloud: changing the size of the machine, operating the stack from another machine, and destroying it.

Run these commands from the stack's directory. For everything else, see [Operate a stack](../../operations.md).

## Troubleshooting { #troubleshooting }

--8<-- "self-hosting-cli/oracle/troubleshooting.md"
