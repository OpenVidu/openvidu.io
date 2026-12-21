---
title: "Self-host OpenVidu"
description: "Run OpenVidu on infrastructure you control, on your own servers or on any major cloud, and choose how to deploy it: with scripts or the OpenVidu CLI."
---

# Self-hosting

OpenVidu runs on infrastructure you control: your laptop for development, your own servers, or AWS, Azure, Google Cloud, Oracle Cloud and DigitalOcean. You choose two things: the **deployment type**, from a single server to a fault-tolerant cluster, and **how to deploy and operate it**, with **Scripts** or with the **OpenVidu CLI**.

## What both have in common { #what-both-have-in-common }

Scripts and the OpenVidu CLI deploy the same OpenVidu, and your application works the same with either:

- **The same deployment types**: Local for development, Single Node, Elastic and High Availability, on your own servers or on any of the five clouds. See [how they compare](deployment-types.md).
- **The same features**: OpenVidu Server (compatible with the LiveKit APIs and SDKs), recording and streaming with Egress, media ingestion with Ingress, [OpenVidu Meet](../../meet/index.md), S3 storage and OpenVidu Dashboard.
- **The same editions**: **COMMUNITY**{ .openvidu-tag .openvidu-community-tag }, open source and free, and **PRO**{ .openvidu-tag .openvidu-pro-tag }, which needs a license and adds 2x performance, advanced observability, and the Elastic and High Availability types.
- **[Ready for production](production-ready/index.md)**: [2x performance](production-ready/performance.md) with PRO, [scalability](production-ready/scalability.md) with Media Nodes that grow and shrink with the load, [fault tolerance](production-ready/fault-tolerance.md) in High Availability, and [observability](production-ready/observability/index.md) with OpenVidu Dashboard and the Grafana stack.

What changes is how you deploy and operate it. The **OpenVidu CLI** is one tool, `ov`, that does both with the same commands on your laptop, on your own servers and on the five clouds. In **auto** mode, `ov` takes care of everything: it installs all that OpenVidu needs and, on a cloud, creates the machines too. In **assisted** mode, it shows you each command to run yourself.

With Scripts, both editions run on Docker Compose. With the OpenVidu CLI, COMMUNITY does too, while PRO runs on **Kubernetes** on your servers and clouds: `ov` installs it and manages it, so you do not need to know Kubernetes. A local deployment is Docker Compose in every case.

Installation, administration, configuration and how-to guides differ between the two: follow those of the section you deployed with.

## Choose how to deploy { #choose-how-to-deploy }

<div class="grid cards" markdown>

-   :material-script-text:{ .lg .middle } **Scripts**

    ---

    Installation scripts for your own servers, and a template for each cloud provider. It is the stable option, and the one we recommend **for production**.

    - [Local (development)](local.md)
    - [Single Node](single-node/index.md)
    - [Elastic](elastic/index.md)
    - [High Availability](ha/index.md)

-   :material-console:{ .lg .middle } **OpenVidu CLI** **BETA**{ .openvidu-tag .openvidu-beta-tag }

    ---

    One tool, `ov`, that deploys and operates OpenVidu everywhere with the same commands. See [how it works](../self-hosting-cli/index.md), [install it](../self-hosting-cli/install-cli.md), and tell us what you think.

    - [Local (development)](../self-hosting-cli/local.md)
    - [Single Node](../self-hosting-cli/single-node/index.md)
    - [Elastic](../self-hosting-cli/elastic/index.md)
    - [High Availability](../self-hosting-cli/ha/index.md)

</div>

| | Scripts | OpenVidu CLI **BETA**{ .openvidu-tag .openvidu-beta-tag } |
| --- | --- | --- |
| **Deploy on your servers** | An installation script on each server | One command, from your machine over SSH or on the server itself |
| **Deploy on a cloud** | Our template, in the provider's console | One command from your machine: `ov` creates the machines and they install OpenVidu |
| **Operate** | On the servers, and in the provider's console | `ov` commands, the same everywhere |
| **Runs on** | Docker Compose | Docker Compose, except **PRO**{ .openvidu-tag .openvidu-pro-tag } on servers and clouds: Kubernetes, which `ov` installs and manages |
| **You need** | A terminal and a browser | A Linux machine to run `ov` |
