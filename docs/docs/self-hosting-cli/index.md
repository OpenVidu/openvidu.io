---
title: "Self-host OpenVidu with the OpenVidu CLI"
description: "Deploy and operate OpenVidu with one command-line tool: on your laptop, on your own servers or on five clouds, from one server to a fault-tolerant cluster."
---

# Self-hosting with the OpenVidu CLI

--8<-- "self-hosting-cli/common/cli-chip.md"

The **OpenVidu CLI** (`ov`) deploys OpenVidu and operates it for its whole life: one tool, with the same commands on your laptop, on your own servers and on AWS, Azure, Google Cloud, Oracle Cloud and DigitalOcean.

[Install the OpenVidu CLI](install-cli.md#install-the-openvidu-cli){ .md-button .md-button--primary } [Operate a stack](operations.md){ .md-button }

Not sure whether to use it? See [how it compares with the standard deployment](../self-hosting/index.md#choose-how-to-deploy). To move an existing deployment to it, see [Upgrade OpenVidu](upgrade.md#migrate-a-deployment-installed-by-installsh).

## Choose your deployment { #choose-your-deployment }

| Where OpenVidu runs | Single Node | Elastic **PRO**{ .openvidu-tag .openvidu-pro-tag } | High Availability **PRO**{ .openvidu-tag .openvidu-pro-tag } |
| --- | :---: | :---: | :---: |
| **Local**: your machine, for development | [Install](local.md) | — | — |
| **On premises**: your own Linux servers | [Install](single-node/on-premises/install.md) | [Install](elastic/on-premises/install.md) | [Install](ha/on-premises/install.md) |
| **AWS** | [Install](single-node/aws/install.md) | [Install](elastic/aws/install.md) | [Install](ha/aws/install.md) |
| **Azure** | [Install](single-node/azure/install.md) | [Install](elastic/azure/install.md) | [Install](ha/azure/install.md) |
| **Google Cloud** | [Install](single-node/gcp/install.md) | [Install](elastic/gcp/install.md) | [Install](ha/gcp/install.md) |
| **Oracle Cloud** | [Install](single-node/oracle/install.md) | [Install](elastic/oracle/install.md) | [Install](ha/oracle/install.md) |
| **DigitalOcean** | [Install](single-node/digitalocean/install.md) | [Install](elastic/digitalocean/install.md) | [Install](ha/digitalocean/install.md) |

Local and Single Node run either edition, **COMMUNITY**{ .openvidu-tag .openvidu-community-tag } or **PRO**{ .openvidu-tag .openvidu-pro-tag }. Not sure which type you need? [Compare the deployment types](../self-hosting/deployment-types.md).

## How OpenVidu is deployed { #how-openvidu-is-deployed }

A deployment is a **stack**, and each stack lives in its own directory:

```bash
mkdir my-stack && cd my-stack
ov stack deploy --environment local      # OpenVidu on this machine, with Docker
ov stack status                          # operate it from this directory
ov stack destroy --delete-data           # and take it down again
```

On your own servers, `--ssh` names the machine to install. On a cloud, `--cloud` creates the machines first:

```bash
ov stack deploy my-stack --environment on-premises --ssh ubuntu@<server> --domain-name openvidu.example.com
ov stack deploy my-stack --cloud aws --aws-region us-east-1
```

### The stack directory { #the-stack-directory }

The directory you deploy from becomes the stack, and every later command is run there (or from anywhere, with `--dir <path>`). It holds:

- **`openvidu-stack.yml`**: the configuration of the deployment and **its credentials**. `ov` writes it for you.
- **`.openvidu/`**: how to reach the stack.

Keep both private. If you lose the directory, recreate it with [`ov stack import`](single-node/on-premises/admin.md#operate-from-another-machine). Every node also has its own copy of `ov`, so `sudo ov stack status` works there too.

### COMMUNITY and PRO: the same commands { #community-and-pro }

You choose the edition with `--edition community` (the default) or `--edition pro`. The commands are the same, and this is what changes:

| | OpenVidu **COMMUNITY**{ .openvidu-tag .openvidu-community-tag } | OpenVidu **PRO**{ .openvidu-tag .openvidu-pro-tag } |
| --- | --- | --- |
| Deployed with | `--edition community` | `--edition pro --openvidu-pro-license <key>` |
| Runs on the server as | Docker Compose and a systemd unit | Kubernetes, which `ov` installs and manages |
| Deployment types | Single Node | Single Node, Elastic, High Availability |
| Where the configuration lives | In the node's files (`/opt/openvidu/config/`) | In the cluster, shared by every administrator |

A local stack runs on Docker Compose with either edition, and PRO needs no license there. To get a license, [create an OpenVidu account :fontawesome-solid-external-link:{.external-link-icon}](../../account.md){:target="_blank"}; there is a 15-day free trial.

### Auto and assisted modes { #auto-and-assisted-modes }

You choose who runs the commands of a deploy:

- **`--mode auto`**: `ov` does. On a cloud it uses **your own tools** (`aws`, `az`, `terraform`…), and shows its plan and asks before creating anything.
- **`--mode assisted`**: you do. `ov` writes the files and prints the commands, for you to review and run.

### Cloud deployments { #cloud-deployments }

`--cloud aws|azure|gcp|oracle|digitalocean` creates the machines with CloudFormation on AWS, Bicep on Azure and Terraform on the others. The machines then install OpenVidu by themselves, and `ov` waits until it is up and registers the stack in your directory.

Recordings and OpenVidu Meet data go to the cloud's object storage. To be able to operate the stack from another machine, deploy it with `--remote-state`: see, for example, [AWS](single-node/aws/admin.md#operate-from-another-machine).
