---
title: "Install OpenVidu Elastic on-premises with the CLI"
description: "Deploy OpenVidu Elastic on your own servers with the OpenVidu CLI: one command installs the master and joins the media nodes you name."
---

# OpenVidu Elastic installation: On-premises

<div class="provider-chip" markdown>

:material-server:{ .provider-chip-icon } On-premises

</div>

--8<-- "self-hosting-cli/common/cli-chip.md"

--8<-- "self-hosting-cli/common/elastic-license-intro.md"

Install OpenVidu Elastic on your own Linux servers with **one command**, and add or remove media nodes later.

=== "Architecture overview"

    This is what the deployment architecture looks like:

    ![OpenVidu Elastic On Premises](../../../../assets/images/platform/self-hosting/elastic/on-premises/elastic-architecture-light.svg#only-light){ .round-corners loading=lazy }
    ![OpenVidu Elastic On Premises](../../../../assets/images/platform/self-hosting/elastic/on-premises/elastic-architecture-dark.svg#only-dark){ .round-corners loading=lazy }

    - The Master Node acts as a load balancer, managing the traffic and distributing it among the Media Nodes and the services on the Master Node.
    - The Master Node runs Caddy as a Layer 4 (TURN with TLS and RTMPS) and Layer 7 (Dashboard, Meet, APIs) reverse proxy.
    - WebRTC traffic (SRTP/SCTP/STUN/TURN) is routed directly to the Media Nodes.

The Master Node runs the data tier (MinIO, Redis, MongoDB), Caddy, the Dashboard and the optional Meet, observability and v2compatibility services. Each Media Node runs OpenVidu Server PRO, Ingress and Egress, and the observability agents.

## Requirements

| Node | CPU | RAM | Disk |
| --- | --- | --- | --- |
| Master Node | 4 cores | 8 GB | 100 GB |
| Media Node (one or more) | 4 cores | 4 GB, or 8 GB if it records | |

- Linux on every machine (Ubuntu recommended). With [live captions](../../../ai/live-captions.md) from a local provider (`vosk` or `sherpa`), the nodes that run them need 8 to 16 GB.
- The nodes must reach each other on their private addresses, and accept the same SSH user, key and port.
- A domain, a certificate and your license, as on a [Single Node](../../single-node/on-premises/install.md#requirements).

## Port rules

Open these inbound ports before deploying. `ov` [checks them](../../single-node/on-premises/install.md#check-the-ports) and prints the command that opens the closed ones.

=== "Master Node"

    | Port | Scope | Level | Description |
    | --- | --- | --- | --- |
    | `443/tcp` | public | required | Caddy: LiveKit API, Dashboard, Meet, WHIP API, TURN with TLS, custom layouts. |
    | `80/tcp` | public | recommended | Caddy: HTTP-to-HTTPS redirect and Let's Encrypt validation. |
    | `6443/tcp` | admin | required | Stack remote admin control protocol: the port your machine administers the stack through. |
    | `22/tcp` | admin | required | SSH: the port `ov` reaches the node through. |

    The firewall of the master must also allow the internal networks `10.42.0.0/16` and `10.43.0.0/16`, and `8472/udp` from the media nodes, which also need its `6443/tcp`.

=== "Media Node"

    | Port | Scope | Level | Description |
    | --- | --- | --- | --- |
    | `443/udp` | public | recommended | OpenVidu LiveKit Server: STUN/TURN over UDP. |
    | `50000-60000/udp` | public | recommended | OpenVidu LiveKit Server: WebRTC media over UDP. |
    | `7881/tcp` | public | recommended | OpenVidu LiveKit Server: WebRTC media over TCP. |
    | `22/tcp` | admin | required | SSH: the port `ov` reaches the node through. |
    | `10250/tcp` | internal | required | Kubernetes cluster traffic, from the master only. |
    | `8472/udp` | internal | required | Kubernetes cluster traffic, from the master only. |

With the `ingress` module, also open `1935/tcp` (RTMP) on the master and `7885/udp` (WHIP) on the media nodes.

!!! info

    Media Nodes also use the WebRTC ports between them, on their private IPs. If you restrict who can reach those ports, allow them.

## Deploy { #deploy }

From an empty directory, with the address of the master in `--ssh` and those of the media nodes in `--media-node`:

```bash
mkdir ov-elastic && cd ov-elastic
ov stack deploy el --edition pro --environment on-premises --deployment-type elastic \
  --ssh ubuntu@10.5.2.3 --ssh-key ~/.ssh/id_ed25519 \
  --media-node 10.5.2.7,10.5.2.8 \
  --openvidu-pro-license <your-license> \
  --domain-name openvidu.example.com --certificate-type letsencrypt \
  --mode auto
```

The domain must point at the master node.

`ov` checks every node first, and stops before installing anything if a required port is closed. Then it installs the master and joins the rest one by one. Wait until everything is ready:

```bash
ov stack status --wait --wait-timeout 15m
```

### If a node fails to join { #if-a-node-fails-to-join }

Fix the cause and run `ov stack deploy` again from the directory. It joins only the nodes that are missing.

## Install on the servers themselves, or review the commands first

- To review every command before running it, use [`--mode assisted`](../../single-node/on-premises/install.md#assisted-mode).
- To install without SSH, use [`--this-node`](../../single-node/on-premises/install.md#install-on-the-server-itself) on the master and then [join each media node](admin.md#add-a-media-node) from the machine itself.

## Configure your application to use the deployment

Your application needs `LIVEKIT_URL`, `LIVEKIT_API_KEY` and `LIVEKIT_API_SECRET`:

```bash
ov stack config get livekit-api-key
ov stack config get livekit-api-secret
```

`LIVEKIT_URL` is your domain, as `wss://yourdomain.example.io/` or `https://yourdomain.example.io/` depending on the client library.

## Configuration and administration

See [Administration](admin.md) to add and remove media nodes, change the configuration and back up.
