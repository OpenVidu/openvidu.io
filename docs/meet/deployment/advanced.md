---
title: "Scalable and fault-tolerant Meet deployments"
description: "Compare OpenVidu Meet deployment types and choose Elastic or High Availability when a single server is no longer enough for your user load."
---

# Scalable and fault-tolerant Meet deployments

!!! info
    **OpenVidu Meet** is under the hood an **OpenVidu Platform** deployment with a module on top of it. Therefore, all deployment documentation for OpenVidu Platform applies to OpenVidu Meet as well. The information in this page is a summary of the different deployment options and the links to their corresponding OpenVidu Platform documentation.

## Deployment types

OpenVidu Meet can be easily deployed in a single server (follow the [basic deployment guide](./basic.md)). However, a single server won't be enough for environments that require scalability and high-availability. For such cases, it is necessary a multi-node deployment.

| Type of deployment        | [**OpenVidu**<br>**Local (development)**{ .nowrap }](#openvidu-local-development)         | <div class="w-10em">[**OpenVidu**<br>**Single Node**{ .nowrap }](#openvidu-single-node)</div> | [**OpenVidu**<br>**Elastic**{ .nowrap }](#openvidu-elastic) | [**OpenVidu**<br>**High Availability**{ .nowrap }](#openvidu-high-availability) |
| ------------------------- | ------------------------------------ | -------------------- | ---------------- | -------------------------- |
| **OpenVidu Edition**          | **COMMUNITY**{ .openvidu-tag .openvidu-community-tag } | **COMMUNITY**{ .openvidu-tag .openvidu-community-tag } **PRO**{ .openvidu-tag .openvidu-pro-tag } | **PRO**{ .openvidu-tag .openvidu-pro-tag } | **PRO**{ .openvidu-tag .openvidu-pro-tag } |
| **Suitability**               | For local development in your laptop | For applications with medium user load | For applications with dynamic user load that require scalability | For applications where both scalability and fault tolerance are critical |
| **Features**                  | Friendly Docker Compose setup with Redis, Egress, Ingress, S3 storage and observability. With automatic certificate management to test across devices in your network | **COMMUNITY**{ .openvidu-tag .openvidu-community-tag } Custom LiveKit distribution with Redis, Egress, Ingress, S3 storage and observability.<br><br>**PRO**{ .openvidu-tag .openvidu-pro-tag } Same features but adding **2x performance** and **advanced observability**. | Same benefits as OpenVidu Single Node plus **2x performance**, **advanced observability** and **scalability** | Same benefits as OpenVidu Elastic plus **fault tolerance** |
| **Number of servers**         | Your laptop | 1 Node | 1 Master Node +<br><span class="nowrap">N Media Nodes</span> | 4 Master Nodes +<br><span class="nowrap">N Media Nodes</span> |
| **Installation instructions** | [Try](./local.md){ .md-button } | [Install](./basic.md){ .md-button } | [Install](../../docs/self-hosting/elastic/index.md){ .md-button } | [Install](../../docs/self-hosting/ha/index.md){ .md-button } |


!!! info
    You can learn more about the <span class="nowrap"><strong>OpenVidu</strong>**COMMUNITY**{ .openvidu-tag .openvidu-community-tag }</span> and <span class="nowrap"><strong>OpenVidu</strong>**PRO**{ .openvidu-tag .openvidu-pro-tag }</span> editions [here](./overview.md#openvidu-meet-editions).

<br>

### OpenVidu Local (development)

!!! info "Run the OpenVidu Local deployment in your machine by following [this guide](./local.md)."

To run OpenVidu in your local machine, this is the quickest option. It is a Docker Compose setup that includes all the necessary services to run OpenVidu in your LAN, including automated SSL certificates that will be valid across all devices in your network.

![OpenVidu Single Node](../../assets/images/home/deployments/openvidu-local-light.svg#only-light){ loading=lazy }
![OpenVidu Single Node](../../assets/images/home/deployments/openvidu-local-dark.svg#only-dark){ loading=lazy }

### OpenVidu Single Node

!!! info "You can install OpenVidu Meet as a Single Node deployment by following the [basic deployment guide](./basic.md). You can also check out the [OpenVidu Platform documentation](../../docs/self-hosting/single-node/index.md) for more detailed installation options."

This is the simplest production-ready OpenVidu deployment available. It provides all the features you need, but lacks scalability and fault tolerance. But make no mistake about it: it is perfectly suitable for medium-scale production deployments. For most projects OpenVidu Single Node will be enough, at least until your user load gets serious. You can host hundreds of simultaneous participants in your rooms by running OpenVidu Community on a sufficiently powerful server!

It is composed of a single OpenVidu Node hosting all the necessary services in a monolithic setup. It comes in two flavors:

 - **OpenVidu Single Node** **COMMUNITY**{ .openvidu-tag .openvidu-community-tag }: all the features you need to build your real-time application.
 - **OpenVidu Single Node** **PRO**{ .openvidu-tag .openvidu-pro-tag }: for those users that want the benefits of OpenVidu PRO in a single-node setup. It includes **2x performance** and **advanced observability** features.

  ![OpenVidu Single Node](../../assets/images/home/deployments/openvidu-single-node-light.svg#only-light){ loading=lazy }
  ![OpenVidu Single Node](../../assets/images/home/deployments/openvidu-single-node-dark.svg#only-dark){ loading=lazy }

### OpenVidu Elastic

!!! info "Install OpenVidu Elastic by following the [OpenVidu Platform guide](../../docs/self-hosting/elastic/index.md)."

This is the intermediate OpenVidu deployment. It provides **scalability** for your video rooms. Suitable for applications with dynamic load in the media plane that require scalability.

It is composed of two different types of nodes, one of them running on a cluster of multiple servers and the other running as a single monolithic server:

- **A cluster of Media Nodes** hosting all the media-related services. Your video rooms scale up and down thanks to this cluster.
- **A single Master Node** hosting all the support services in a monolithic setup.

  ![OpenVidu Elastic](../../assets/images/home/deployments/openvidu-elastic-light.svg#only-light){ loading=lazy }
  ![OpenVidu Elastic](../../assets/images/home/deployments/openvidu-elastic-dark.svg#only-dark){ loading=lazy }

### OpenVidu High Availability

!!! info "Install OpenVidu High Availability by following the [OpenVidu Platform guide](../../docs/self-hosting/ha/index.md)."

This is the most complete OpenVidu deployment. It provides **scalability** for your video rooms and **fault tolerance** in all its services. Suitable for applications where both scalability and availability are critical.

It is composed of two different types of nodes running on two separate clusters:

- **A cluster of Media Nodes** hosting all the media-related services. Your video rooms scale up and down thanks to this cluster. The minimum number of nodes in this cluster is **1**, and it is designed to scale up and down dynamically according to workload.
- **A cluster of Master Nodes** hosting all the support services in their high availability format. Your deployment is fault-tolerant thanks to this cluster. The minimum number of nodes in this cluster is **4**, and it is designed to have a fixed number of nodes at all times.

  ![OpenVidu High Availability cluster](../../assets/images/home/deployments/openvidu-ha-light.svg#only-light){ loading=lazy }
  ![OpenVidu High Availability cluster](../../assets/images/home/deployments/openvidu-ha-dark.svg#only-dark){ loading=lazy }

## Proxies, load balancers and Redis

Any OpenVidu Meet replica can serve any participant, so a load balancer in front of several replicas needs no sticky sessions. A proxy or load balancer of your own has the same [networking requirements](./basic.md#networking) as in a single server.

The replicas relay realtime messages to each other through Redis publish/subscribe. If OpenVidu Meet connects to an external Redis with a user restricted by ACL (`MEET_REDIS_USERNAME`), grant that user the channel permission `&ov_meet:*`.

## Content Security Policy

OpenVidu Meet sends no Content Security Policy. If a proxy or load balancer in front of it adds one, the chat's emoji picker needs `style-src 'unsafe-inline'` and does not work under `require-trusted-types-for 'script'`. The picker downloads its data from the OpenVidu Meet server itself, so `connect-src` for that origin is enough. For a policy on the page that embeds the Web Component, see [its requirements](../embedded/reference/webcomponent.md#content-security-policy).
