---
title: "OpenVidu Meet deployment overview"
description: "The four ways to run OpenVidu Meet, from a local Docker Compose setup to a fault-tolerant cluster, and how to choose between them."
---

# OpenVidu Meet deployment overview

## Production ready

OpenVidu Meet is designed to be **self-hosted**, whether it is on premises or in a cloud provider. It brings to your own managed service advanced capabilities usually reserved only for SaaS solutions. There are two main reasons why you may need to self-host the real-time solution yourself:

--8<-- "self-hosting/common/production-ready.md"

## OpenVidu Meet editions

OpenVidu Meet is available in two editions:

### OpenVidu **COMMUNITY**{ .openvidu-tag .openvidu-community-tag }

It is completely **open-source and free to use**. It includes all the features you need for your video conferencing solution. Everything listed in the [Features](../index.md#features) section is available in OpenVidu Meet COMMUNITY: HD video, HiFi audio, recording, screen sharing, chat, virtual backgrounds, and more.

OpenVidu Meet COMMUNITY is perfect for production deployments with moderate user load. It can be easily deployed on your own servers, and you can customize its branding to match your organization’s identity. If necessary, upgrading to OpenVidu PRO is seamless and non-disruptive.

### OpenVidu **PRO**{ .openvidu-tag .openvidu-pro-tag }

It is OpenVidu's **commercial edition** and requires a license. It is meant for high demanding environments with significant user load. On top of every functional feature available in OpenVidu COMMUNITY, OpenVidu PRO brings **2x performance**, **advanced observability**, **scalability** and **fault tolerance** features. As well as **priority support** from our team of experts.

OpenVidu PRO follows a simple pricing model based on the size of your deployment (number of CPU cores). Check the [OpenVidu pricing page](../../pricing.md) for more details.

!!! info
    Different OpenVidu [deployment types](#deployment-types) support different editions.

## Chat saving { #chat-saving }

To [save the chat](../features/meetings/configuration.md#chat-saving) of a room, the OpenVidu Meet server joins each meeting like a participant that receives no media. In every deployment type, the server needs **WebRTC reach to the media nodes**, the way a browser does. When it has none, meetings and their live chat work, but no message is saved and the server logs an error naming the room.

## Deployment types

OpenVidu Meet offers **user-friendly installers** that facilitate quick **on-premises deployments**, so you can self-host your real-time solution in your own infrastructure or any cloud provider.

The following documentation pages focus on three different deployments:

- [Local deployment](./local.md), to test and develop in your machine.
- [Basic deployment](./basic.md), a production installation requiring a single server.
- [Advanced deployments](./advanced.md), a production installation requiring multiple servers for scalability and high-availability.

The table below summarizes the main characteristics of each deployment type.

| Type of deployment        | **OpenVidu Meet:**{ .nowrap }<br>**Local deployment** | <div class="w-10em">**OpenVidu Meet:**<br>**Basic deployment**{ .nowrap }</div> | **OpenVidu Meet:**<br>**Advanced deployment**{ .nowrap } |
| ------------------------- | ------------------------------------ | -------------------- | ---------------- |
| **OpenVidu Edition**          | **COMMUNITY**{ .openvidu-tag .openvidu-community-tag } | **COMMUNITY**{ .openvidu-tag .openvidu-community-tag } | **PRO**{ .openvidu-tag .openvidu-pro-tag } |
| **Suitability**               | Suitable to test and develop | Suitable for production applications with medium user load | Suitable for production applications with dynamic user load and need for high availability |
| **Features**               | Try out all OpenVidu Meet features in your laptop | All OpenVidu Meet features, ready for production | All OpenVidu Meet features ready for production, plus **2x performance**, **advanced observability**, **scalability** and **fault tolerance** |
| **Number of servers**         | Your laptop | 1 server | Multiple servers |
| **Installation instructions** | [Try](./local.md){ .md-button } | [Install](./basic.md){ .md-button } | [Install](./advanced.md){ .md-button } |
