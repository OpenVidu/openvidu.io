---
title: "OpenVidu deployment types compared"
description: "The four OpenVidu deployment types side by side: local for development, Single Node for steady load, Elastic for scale, High Availability for both."
---

# Deployment types

You can self-host OpenVidu in your own infrastructure or in any cloud provider, with one of these deployment types, depending on your needs.

| Type of deployment        | [**OpenVidu**<br>**Local (development)**{ .nowrap }](#openvidu-local-development)         | <div class="w-10em">[**OpenVidu**<br>**Single Node**{ .nowrap }](#openvidu-single-node)</div> | [**OpenVidu**<br>**Elastic**{ .nowrap }](#openvidu-elastic) | [**OpenVidu**<br>**High Availability**{ .nowrap }](#openvidu-high-availability) |
| ------------------------- | ------------------------------------ | -------------------- | ---------------- | -------------------------- |
| **OpenVidu Edition**          | **COMMUNITY**{ .openvidu-tag .openvidu-community-tag } **PRO**{ .openvidu-tag .openvidu-pro-tag } | **COMMUNITY**{ .openvidu-tag .openvidu-community-tag } **PRO**{ .openvidu-tag .openvidu-pro-tag } | **PRO**{ .openvidu-tag .openvidu-pro-tag } | **PRO**{ .openvidu-tag .openvidu-pro-tag } |
| **Suitability**               | For local development in your laptop | For applications with medium user load | For applications with dynamic user load that require scalability | For applications where both scalability and fault tolerance are critical |
| **Features**                  | Friendly Docker Compose setup with Redis, Egress, Ingress, S3 storage and OpenVidu Dashboard. With automatic certificate management to test across devices in your network | **COMMUNITY**{ .openvidu-tag .openvidu-community-tag } Custom LiveKit distribution with Redis, Egress, Ingress, S3 storage and observability.<br><br>**PRO**{ .openvidu-tag .openvidu-pro-tag } Same features but adding **2x performance** and **advanced observability**. | Same benefits as OpenVidu Single Node plus **2x performance**, **advanced observability** and **scalability** | Same benefits as OpenVidu Elastic plus **fault tolerance** |
| **Number of servers**         | Your laptop | 1 Node | 1 Master Node +<br><span class="nowrap">N Media Nodes</span> | 4 Master Nodes +<br><span class="nowrap">N Media Nodes</span> |
| **Install**                   | [:material-script-text: Scripts](./local.md){ .md-button .md-button--primary .ov-install-btn } [:material-console: CLI](../self-hosting-cli/local.md){ .md-button .ov-install-btn } | [:material-script-text: Scripts](./single-node/index.md){ .md-button .md-button--primary .ov-install-btn } [:material-console: CLI](../self-hosting-cli/single-node/index.md){ .md-button .ov-install-btn } | [:material-script-text: Scripts](./elastic/index.md){ .md-button .md-button--primary .ov-install-btn } [:material-console: CLI](../self-hosting-cli/elastic/index.md){ .md-button .ov-install-btn } | [:material-script-text: Scripts](./ha/index.md){ .md-button .md-button--primary .ov-install-btn } [:material-console: CLI](../self-hosting-cli/ha/index.md){ .md-button .ov-install-btn } |

Every deployment type can be installed in two ways:

- **Scripts**: an installation script that you run on your own servers, or a template that you launch in your cloud provider. You then administer the deployment by connecting to its nodes. It is the stable option, recommended for production.
- **OpenVidu CLI** **BETA**{ .openvidu-tag .openvidu-beta-tag }: a command-line tool, `ov`, that you install on your computer. The same commands deploy OpenVidu on your laptop, on your own servers or in your cloud provider, and then operate it: status, logs, configuration and updates. It is the direction OpenVidu is moving in.

To compare them in more detail, see [Choose how to deploy](index.md#choose-how-to-deploy).

## OpenVidu Local (development)

To run OpenVidu in your local machine, this is the quickest option. It is a Docker Compose setup that includes all the necessary services to run OpenVidu in your LAN, including automated SSL certificates that will be valid across all devices in your network.

It comes in two flavors:

 - **OpenVidu Local** **COMMUNITY**{ .openvidu-tag .openvidu-community-tag }: mirrors the experience of **OpenVidu Single Node** **COMMUNITY**{ .openvidu-tag .openvidu-community-tag }, fine-tuned for local development.
 - **OpenVidu Local** **PRO**{ .openvidu-tag .openvidu-pro-tag }: mirrors the experience of **OpenVidu Single Node** **PRO**{ .openvidu-tag .openvidu-pro-tag }, fine-tuned for local development. In this case, OpenVidu runs in evaluation mode for free for development and testing purposes (some limits apply: maximum 8 Participants across all Rooms, maximum 5 minutes duration per Room).

![OpenVidu Single Node](../../assets/images/home/deployments/openvidu-local-light.svg#only-light){ loading=lazy }
![OpenVidu Single Node](../../assets/images/home/deployments/openvidu-local-dark.svg#only-dark){ loading=lazy }

## OpenVidu Single Node

This is the simplest production-ready OpenVidu deployment available. It provides all the features you need, but lacks scalability and fault tolerance. But make no mistake about it: it is perfectly suitable for medium-scale production deployments. For most projects, OpenVidu Single Node will be enough, at least until your user load gets serious. You can host hundreds of simultaneous participants in your rooms by running OpenVidu Community on a sufficiently powerful server!

It is composed of a single OpenVidu Node hosting all the necessary services in a monolithic setup. It comes in two flavors:

 - **OpenVidu Single Node** **COMMUNITY**{ .openvidu-tag .openvidu-community-tag }: all the features you need to build your real-time application.
 - **OpenVidu Single Node** **PRO**{ .openvidu-tag .openvidu-pro-tag }: for users who want the benefits of OpenVidu PRO in a single-node setup. It includes **2x performance** and **advanced observability** features.

  ![OpenVidu Single Node](../../assets/images/home/deployments/openvidu-single-node-light.svg#only-light){ loading=lazy }
  ![OpenVidu Single Node](../../assets/images/home/deployments/openvidu-single-node-dark.svg#only-dark){ loading=lazy }

## OpenVidu Elastic

This is the intermediate OpenVidu deployment. It provides **scalability** for your video rooms. Suitable for applications with dynamic load in the media plane that require scalability.

It is composed of two different types of nodes, one of them running on a cluster of multiple servers and the other running as a single monolithic server:

- **A cluster of Media Nodes** hosting all the media-related services. Your video rooms scale up and down thanks to this cluster.
- **A single Master Node** hosting all the support services in a monolithic setup.

  ![OpenVidu Elastic](../../assets/images/home/deployments/openvidu-elastic-light.svg#only-light){ loading=lazy }
  ![OpenVidu Elastic](../../assets/images/home/deployments/openvidu-elastic-dark.svg#only-dark){ loading=lazy }

## OpenVidu High Availability

This is the most complete OpenVidu deployment. It provides **scalability** for your video rooms and **fault tolerance** in all its services. Suitable for applications where both scalability and availability are critical.

It is composed of two different types of nodes running on two separate clusters:

- **A cluster of Media Nodes** hosting all the media-related services. Your video rooms scale up and down thanks to this cluster. The minimum number of nodes in this cluster is **1**, and it is designed to scale up and down dynamically according to workload.
- **A cluster of Master Nodes** hosting all the support services in their high availability format. Your deployment is fault-tolerant thanks to this cluster. The minimum number of nodes in this cluster is **4**, and it is designed to have a fixed number of nodes at all times.

  ![OpenVidu High Availability cluster](../../assets/images/home/deployments/openvidu-ha-light.svg#only-light){ loading=lazy }
  ![OpenVidu High Availability cluster](../../assets/images/home/deployments/openvidu-ha-dark.svg#only-dark){ loading=lazy }

## Node services

OpenVidu is composed of several services that work together to provide a complete videoconferencing solution. Every service runs as a container, coordinated with Docker Compose. The exception is OpenVidu **PRO**{ .openvidu-tag .openvidu-pro-tag } deployed on servers or clouds with the OpenVidu CLI, which runs them on Kubernetes.

### Master Node services

| SERVICE                | DESCRIPTION |
| :--------------------- | :---------- |
| **[OpenVidu Meet](../../meet/index.md)**      | A high-quality video calling service based on OpenVidu. |
| **OpenVidu Dashboard** | Web application interface for managing your cluster and visualizing your Rooms. |
| **OpenVidu Operator**  | Module that supervises the high availability services and updates the loadbalancing configuration dynamically. Only in deployments made with scripts. |
| **Redis**              | Database used to share transient information between Media Nodes and coordinate them. In [OpenVidu High Availability](#openvidu-high-availability) this is an instance of a [Redis Cluster :fontawesome-solid-external-link:{.external-link-icon}](https://redis.io/docs/latest/operate/oss_and_stack/management/scaling/){:target="_blank"}. |
| **MongoDB**            | Database used to store analytics and monitoring persistent data. In [OpenVidu High Availability](#openvidu-high-availability) this is an instance of a [MongoDB Replica Set :fontawesome-solid-external-link:{.external-link-icon}](https://www.mongodb.com/docs/manual/replication/){:target="_blank"}. |
| **Minio**              | S3 bucket used to store recordings and common node configurations. In [OpenVidu High Availability](#openvidu-high-availability) this is an instance of a [Minio Multi-Node :fontawesome-solid-external-link:{.external-link-icon}](https://docs.min.io/aistor/installation/linux/){:target="_blank"}. |
| **Caddy**              | Reverse proxy used as a loadbalancer to distribute client connections across your nodes and automatically manage your TLS certificate. |
| **Mimir (observability)**    | Module used to store metrics from Prometheus. |
| **Alloy (observability)**    | Module used to collect logs from all services and send them to Loki. |
| **Loki (observability)**     | Module used to store logs. |
| **Grafana (observability)**  | Module used to visualize logs and metrics in dashboards. |

### Media Node services

| SERVICE             | DESCRIPTION |
| :------------------ | :---------- |
| **OpenVidu Server** | Media server used to stream real-time video, audio and data. Based on SFUs LiveKit and mediasoup. |
| **Egress Server**   | Module used to export media from a Room (for example, recordings or RTMP broadcasting). See [Egress](../reference/egress.md). |
| **Ingress Server**  | Module used to import media into a Room (for example, an MP4 video or an RTSP stream). See [Ingress](../reference/ingress.md). |
| **Agents**          | Modules used to add AI capabilities to Rooms. See [AI Services](../ai/overview.md). |
| **Caddy**           | Reverse proxy used as a loadbalancer to distribute the load generated by the Media Nodes over the Minio, Mimir and Loki cluster. |
| **Prometheus (observability)** | Module used to collect metrics from OpenVidu Server and send them to Loki. |
| **Alloy (observability)**   | Module used to collect logs from all services and send them to Loki. |
