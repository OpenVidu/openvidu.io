---
title: "Self-host OpenVidu"
description: "Run OpenVidu on infrastructure you control, on your own servers or on any major cloud, and choose how to deploy it: standard deployment or OpenVidu CLI."
---

# Self-hosting

OpenVidu runs on infrastructure you control: your laptop for development, your own servers, or AWS, Azure, Google Cloud, Oracle Cloud and DigitalOcean. You choose two things: the **deployment type**, from a single server to a fault-tolerant cluster, and **how to deploy and operate it**.

## Choose how to deploy { #choose-how-to-deploy }

There are two ways to deploy OpenVidu, with the same deployment types.

<div class="grid cards" markdown>

-   :material-script-text:{ .lg .middle } **Standard**

    ---

    Installation scripts for your own servers, and a template for each cloud provider. It is the stable option, and the one we recommend **for production**.

    - [Local (development)](local.md)
    - [Single Node](single-node/index.md)
    - [Elastic](elastic/index.md)
    - [High Availability](ha/index.md)

-   :material-console:{ .lg .middle } **OpenVidu CLI** **BETA**{ .openvidu-tag .openvidu-beta-tag }

    ---

    One command-line tool, `ov`, that deploys and operates OpenVidu everywhere with the same commands. Try it and tell us what you think.

    - [What it is and how it works](../self-hosting-cli/index.md)
    - [Install the CLI](../self-hosting-cli/install-cli.md)
    - [Choose your deployment](../self-hosting-cli/index.md#choose-your-deployment)

</div>

| | Standard | OpenVidu CLI **BETA**{ .openvidu-tag .openvidu-beta-tag } |
| --- | --- | --- |
| **Deploy on your servers** | An installation script on each server | One command from your machine, over SSH |
| **Deploy on a cloud** | The provider's console, with our template | One command from your machine, with your own cloud tools |
| **Operate** | On the servers, and in the provider's console | `ov` commands, the same everywhere |
| **COMMUNITY**{ .openvidu-tag .openvidu-community-tag } **runs on** | Docker Compose | Docker Compose |
| **PRO**{ .openvidu-tag .openvidu-pro-tag } **runs on** | Docker Compose | Kubernetes, which `ov` installs and manages |
| **You need** | A terminal and a browser | A Linux machine to run `ov` |

You can convert a standard deployment on your own servers to the OpenVidu CLI later. One created from a cloud template cannot be converted yet. See [Upgrade OpenVidu](../self-hosting-cli/upgrade.md#migrate-a-deployment-installed-by-installsh).

## What both have in common { #what-both-have-in-common }

These pages apply to your deployment however you made it:

- [**Deployment types**](deployment-types.md): Local, Single Node, Elastic and High Availability compared, and the services each one runs.
- [**Performance**](production-ready/performance.md): what 2x performance means, with benchmarks.
- [**Scalability**](production-ready/scalability.md): how the load is distributed among the media nodes, and autoscaling.
- [**Fault tolerance**](production-ready/fault-tolerance.md): what happens when a node fails.
- [**Observability**](production-ready/observability/index.md): OpenVidu Dashboard and the Grafana stack.

Installation, administration, configuration and how-to guides are different in each one: follow the ones of the section you deployed with.

## Which one do I have? { #which-one-do-i-have }

Run this on a node of your deployment:

```bash
command -v ov
```

If it prints a path, such as `/usr/local/bin/ov`, the deployment was made with the **OpenVidu CLI**. If it prints nothing, it is a **standard** deployment.
