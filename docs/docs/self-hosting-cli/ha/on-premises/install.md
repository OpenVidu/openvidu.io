---
title: "Install OpenVidu HA on-premises with the CLI"
description: "Deploy OpenVidu High Availability on your own servers with one command of the OpenVidu CLI: four masters and the media nodes, behind a load balancer."
---

# OpenVidu High Availability installation: On-premises

<div class="provider-chip" markdown>

:material-server:{ .provider-chip-icon } On-premises

</div>

--8<-- "self-hosting-cli/common/cli-chip.md"

--8<-- "self-hosting-cli/common/ha-license-intro.md"

Install OpenVidu High Availability on your own Linux servers with **one command**: **four master nodes** and one or more media nodes. It keeps working if you lose any one of the masters.

There are two ways to expose the four masters:

- **[A DNS record per master](#deploy-with-a-dns-record-per-master)**: the simplest one, with nothing in front of them.
- **[A TCP load balancer](#behind-a-load-balancer)** in front of them: the one for production, because it keeps users away from a master that is down.

=== "Architecture overview"

    This is how the architecture of a production deployment looks:

    ![OpenVidu High Availability Architecture with Network Load Balancer](../../../../assets/images/platform/self-hosting/ha/on-premises/ha-nlb-architecture-light.svg#only-light){ .round-corners loading=lazy }
    ![OpenVidu High Availability Architecture with Network Load Balancer](../../../../assets/images/platform/self-hosting/ha/on-premises/ha-nlb-architecture-dark.svg#only-dark){ .round-corners loading=lazy }

    - A Network Load Balancer (TCP/UDP) distributes traffic across all Master Nodes.
    - WebRTC traffic (SRTP/SCTP/STUN/TURN) is routed directly to the Media Nodes.

Each Master Node runs the clustered data tier (MinIO, the MongoDB replica set, Redis behind Sentinel), Caddy, the Dashboard and the optional Meet, observability and v2compatibility services, with one replica of each clustered service per master. Each Media Node runs OpenVidu Server PRO, Ingress and Egress, and the observability agents.

## Requirements

| Node | CPU | RAM | Disk |
| --- | --- | --- | --- |
| Master Node (four) | 4 cores | 8 GB | 100 GB |
| Media Node (one or more) | 4 cores | 4 GB, or 8 GB if it records | |

- Linux on every machine (Ubuntu recommended). With [live captions](../../../ai/live-captions.md) from a local provider (`vosk` or `sherpa`), the nodes that run them need 8 to 16 GB.
- The nodes must reach each other on their private addresses, and accept the same SSH user, key and port. The Media Nodes also need a public IP.
- A domain, a certificate and your license, as on a [Single Node](../../single-node/on-premises/install.md#requirements).

## Port rules

Open these inbound ports before deploying. `ov` [checks them](../../single-node/on-premises/install.md#check-the-ports) and prints the command that opens the closed ones.

=== "Master Node"

    | Port | Scope | Level | Description |
    | --- | --- | --- | --- |
    | `443/tcp` | public | required | Caddy: LiveKit API, Dashboard, Meet, WHIP API, TURN with TLS, custom layouts. |
    | `80/tcp` | public | recommended | Caddy: HTTP-to-HTTPS redirect and Let's Encrypt validation. |
    | `6443/tcp` | admin | required | Stack remote admin control protocol: the port your machine administers the stack through; also between masters. |
    | `22/tcp` | admin | required | SSH: the port `ov` reaches the node through. |
    | `2379-2380/tcp` | internal | required | Kubernetes cluster traffic (cluster state and its replication), between masters. |
    | `10250/tcp` | internal | required | Kubernetes cluster traffic (node control), between masters and from the media nodes. |
    | `8472/udp` | internal | required | Kubernetes cluster traffic (overlay network), between all nodes. |

    The firewall of each master must also allow the internal networks `10.42.0.0/16` and `10.43.0.0/16`.

=== "Media Node"

    | Port | Scope | Level | Description |
    | --- | --- | --- | --- |
    | `443/udp` | public | recommended | OpenVidu LiveKit Server: STUN/TURN over UDP. |
    | `50000-60000/udp` | public | recommended | OpenVidu LiveKit Server: WebRTC media over UDP. |
    | `7881/tcp` | public | recommended | OpenVidu LiveKit Server: WebRTC media over TCP. |
    | `22/tcp` | admin | required | SSH: the port `ov` reaches the node through. |
    | `10250/tcp` | internal | required | Kubernetes cluster traffic, from the masters only. |
    | `8472/udp` | internal | required | Kubernetes cluster traffic, from the masters only. |

With the `ingress` module, also open `1935/tcp` (RTMP) on the masters and `7885/udp` (WHIP) on the media nodes.

!!! info

    Media Nodes also use the WebRTC ports between them, on their private IPs. If you restrict who can reach those ports, allow them.

## Deploy { #deploy }

From an empty directory, with the address of one master in `--ssh`, the other **three** in `--master-node` and the media nodes in `--media-node`:

```bash
mkdir ov-ha && cd ov-ha
ov stack deploy ha --edition pro --environment on-premises --deployment-type ha \
  --ssh ubuntu@10.5.2.3 --ssh-key ~/.ssh/id_ed25519 \
  --master-node 10.5.2.4,10.5.2.5,10.5.2.6 \
  --media-node 10.5.2.7 \
  --openvidu-pro-license <your-license> \
  --domain-name openvidu.example.com \
  --certificate-type owncert --owncert-public-key ~/certs/fullchain.pem --owncert-private-key ~/certs/privkey.pem \
  --mode auto
```

`ov` checks every node first, and stops before installing anything if a required port is closed. Then it installs the first master and joins the rest one by one. Wait until everything is ready:

```bash
ov stack status --wait --wait-timeout 20m
```

### If a node fails to join { #if-a-node-fails-to-join }

Fix the cause and run `ov stack deploy` again from the directory. It joins only the nodes that are missing.

## Expose the masters { #expose-the-masters }

### With a DNS record per master { #deploy-with-a-dns-record-per-master }

Create one `A` record per master for the domain. The certificate must be `owncert`, or `selfsigned` for testing.

### Behind a load balancer { #behind-a-load-balancer }

Point the domain at the load balancer, and forward these ports to the four masters:

| Port | Why |
| --- | --- |
| `443/tcp` | Public traffic, and the health check. |
| `80/tcp` | The redirect from HTTP to HTTPS. |
| `6443/tcp` | `ov` administers the stack through it. |
| `1935/tcp` | RTMP, with the `ingress` module. |

- **Use TCP passthrough**, without terminating TLS. The certificate must be `owncert` or `selfsigned`: **Let's Encrypt does not work** here. If your load balancer terminates TLS, add `--external-load-balancer`.
- If you deploy through the **public addresses** of the nodes, the check may report internal ports as closed (`6443`, `8472`, `2379-2380`, `10250`) although they are open. Make sure they are, and add `--skip-port-check`.

To send all the traffic through the load balancer, WebRTC included, see [Force media traffic through port 443](../../how-to-guides/force-single-port.md).

## Configure your application to use the deployment

Your application needs `LIVEKIT_URL`, `LIVEKIT_API_KEY` and `LIVEKIT_API_SECRET`:

```bash
ov stack config get livekit-api-key
ov stack config get livekit-api-secret
```

`LIVEKIT_URL` is your domain, as `wss://yourdomain.example.io/` or `https://yourdomain.example.io/` depending on the client library.

## Configuration and administration

See [Administration](admin.md) to add and remove media nodes, change the configuration and back up.
