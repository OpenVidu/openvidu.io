---
title: "Self-host OpenVidu with the OpenVidu CLI"
description: "Deploy and operate OpenVidu with one command-line tool: on your laptop, on your own servers or on five clouds, from one server to a fault-tolerant cluster."
---

# Self-hosting with the OpenVidu CLI

--8<-- "self-hosting-cli/common/cli-chip.md"

The **OpenVidu CLI** (`ov`) is one command-line tool that deploys OpenVidu and operates it for its whole life. One command installs a complete OpenVidu stack on your laptop, on your own Linux servers or on AWS, Azure, Google Cloud, Oracle Cloud and DigitalOcean, from a single server to a fault-tolerant cluster. The same commands then check the stack, change its configuration, turn its features on and off, update it and take it down.

This page is a high-level overview of how it works. To compare it with the deployment with scripts, see [Choose how to deploy](../self-hosting/index.md#choose-how-to-deploy).

## To deploy an OpenVidu Stack { #how-openvidu-is-deployed }

Give `ov stack deploy` a name: `ov` creates a directory with that name where you run it, and deploys the stack from there.

This deploys OpenVidu on your machine, for development. With the defaults, it is a local **COMMUNITY**{ .openvidu-tag .openvidu-community-tag } stack on Docker:

```bash
ov stack deploy my-stack
```

This deploys OpenVidu for production on your own server, as a Single Node with its own domain:

```bash
ov stack deploy my-stack --environment on-premises --ssh ubuntu@<server> --domain-name openvidu.example.com
```

To operate the stack, enter its directory and run the commands from there:

```bash
cd my-stack
ov stack status
```

From anywhere else, add `--dir <path>` to point at it.

## The stack directory { #the-stack-directory }

The directory you deploy describes the stack. It holds:

- **`openvidu-stack.yml`**: the configuration of the deployment and **its credentials**. `ov` writes it for you.
- **`.openvidu/`**: how `ov` reaches the stack.

Keep both private. The servers of a stack also have their own copy of `ov`, so `sudo ov stack status` works on them too.

## COMMUNITY and PRO { #community-and-pro }

Choose the edition with `--edition community`, the default, or `--edition pro`. The commands are the same for both:

| | OpenVidu **COMMUNITY**{ .openvidu-tag .openvidu-community-tag } | OpenVidu **PRO**{ .openvidu-tag .openvidu-pro-tag } |
| --- | --- | --- |
| Deployed with | `--edition community` | `--edition pro --openvidu-pro-license <key>` |
| Deployment types | Single Node | Single Node, Elastic, High Availability |

A [local](local.md) PRO stack needs no license: it runs in evaluation mode. To get a license, [create an OpenVidu account :fontawesome-solid-external-link:{.external-link-icon}](../../account.md){:target="_blank"}; there is a 15-day free trial.

## Auto and assisted modes { #auto-and-assisted-modes }

On a server or a cloud, `--mode` chooses how the deploy runs. Without it, `ov` asks:

- **Auto** (`--mode auto`): `ov` takes care of everything. It installs all the stack needs on the machines, Docker or Kubernetes included, deploys OpenVidu and waits until it answers. On a cloud it creates the machines too, after showing you its plan. One command, and your stack is ready.
- **Assisted** (`--mode assisted`): you see each step `ov` takes, one by one, and run it yourself. `ov` writes the files and prints every command, so you know exactly what changes on your machines before it happens.

!!! warning "Assisted mode works when you follow its commands"

    `ov` guarantees an assisted deploy only when you run the commands it prints, as it prints them. If you skip one, change one or modify things by hand, the stack may not work.

## Cloud deployments { #cloud-deployments }

`ov` deploys OpenVidu on **AWS**, **Azure**, **Google Cloud**, **Oracle Cloud** and **DigitalOcean** with one command, using your own cloud tools and credentials. `--cloud` creates the machines, the machines install OpenVidu by themselves, and `ov` waits until the stack is up:

```bash
ov stack deploy my-stack --cloud aws --aws-region us-east-1
```

You lose nothing compared with the deployment with scripts: the same deployment types on the same five clouds, from Single Node to High Availability. And once it is up, you operate a cloud stack with the same commands as any other.

## Operate the stack { #operate-the-stack }

The same commands operate every stack, local, on your servers or on a cloud, COMMUNITY or PRO. Run them from the stack's directory:

```bash
ov stack status                                          # the state of each service
ov stack logs meet -f                                    # follow the logs of one service
ov stack config set dashboard-admin-password=<password>  # change the configuration, restarting only what it affects
ov stack module add ingress                              # turn a feature on while the stack runs
ov stack update                                          # upgrade a server or cloud stack to the version of your ov
```

For everything else, see [Operate a stack](operations.md).

## Get started { #get-started }

1. [Install the OpenVidu CLI](install-cli.md#install-the-openvidu-cli).
2. [Choose your deployment](#choose-your-deployment), below, and follow its installation guide.
3. Follow the [first steps](first-steps.md): check that it works, make a test call and connect your application.
4. [Operate the stack](operations.md) from then on, and see [what to do when something does not work](troubleshooting.md).

Already running OpenVidu installed with scripts on your own servers? [Convert it into a stack](upgrade.md#migrate-a-deployment-installed-by-installsh).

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
