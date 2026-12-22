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

Install OpenVidu High Availability on your own Linux servers with **one command**: **four Master Nodes** and one or more Media Nodes. From your machine, `ov` checks every server over SSH, installs the first master and joins the rest to it. The stack keeps working if you lose any one of the masters.

There are two ways to expose the four masters:

- **[A DNS record per master](#deploy-with-a-dns-record-per-master)**: the simplest one, with nothing in front of them.
- **[A TCP load balancer](#behind-a-load-balancer)** in front of them: the one for production, because it keeps users away from a master that is down.

=== "Architecture overview"

    This is how the architecture of a production deployment looks:

    ![OpenVidu High Availability Architecture with Network Load Balancer](../../../../assets/images/platform/self-hosting/ha/on-premises/ha-nlb-architecture-light.svg#only-light){ .round-corners loading=lazy }
    ![OpenVidu High Availability Architecture with Network Load Balancer](../../../../assets/images/platform/self-hosting/ha/on-premises/ha-nlb-architecture-dark.svg#only-dark){ .round-corners loading=lazy }

    - A Network Load Balancer (TCP/UDP) distributes traffic across all Master Nodes.
    - WebRTC traffic (SRTP/SCTP/STUN/TURN) is routed directly to the Media Nodes.

Each Master Node runs the clustered data tier (MinIO, the MongoDB replica set, Redis behind Sentinel), Caddy, the Dashboard, OpenVidu Meet, the observability services and, when you add it, V2 Compatibility, with one replica of each clustered service per master. Each Media Node runs OpenVidu Server PRO, Egress, Ingress when you add it, and the observability agents. A new stack runs the modules `egress`, `dashboard`, `meet` and `observability`; Ingress and V2 Compatibility are off until you [add them](#modules).

## Requirements { #requirements }

| Node | CPU | RAM | Disk |
| --- | --- | --- | --- |
| Master Node (four) | 4 cores | 8 GB | 100 GB |
| Media Node (one or more) | 4 cores | 4 GB, or 8 GB if it records | |

- Linux on every machine (Ubuntu recommended). With [live captions](../../../ai/live-captions.md) from a local provider (`vosk` or `sherpa`), the nodes that run them need 8 to 16 GB.
- The nodes must reach each other on their private addresses, and accept the same SSH user, key and port. The Media Nodes also need a public IP.
- A domain, a certificate and your license, as on a [Single Node](../../single-node/on-premises/install.md#requirements). Let's Encrypt does not work here: see [Expose the masters](#expose-the-masters) for the certificate.

## Port rules { #port-rules }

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

## Expose the masters { #expose-the-masters }

Choose how users reach the four masters before you deploy, because the domain points there.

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

## Deploy { #deploy }

Run the deploy from the directory where you keep your stacks: `ov stack deploy my-stack` creates `./my-stack`. Name one master in `--ssh`, the other **three** in `--master-node` and the Media Nodes in `--media-node`, by their addresses; `ov` reaches all of them with the user, key and port of `--ssh`.

This deploys a High Availability stack with four masters (`10.0.0.3` to `10.0.0.6`) and one Media Node, with your own certificate:

```console
$ ov stack deploy my-stack --edition pro --environment on-premises --deployment-type ha \
    --ssh ubuntu@10.0.0.3 --ssh-key ~/.ssh/id_ed25519 \
    --master-node 10.0.0.4,10.0.0.5,10.0.0.6 \
    --media-node 10.0.0.7 \
    --openvidu-pro-license <your-license> \
    --domain-name openvidu.example.com \
    --certificate-type owncert --owncert-public-key ~/certs/fullchain.pem --owncert-private-key ~/certs/privkey.pem \
    --mode auto
the stack's directory: /home/ubuntu/my-stack

▶ Check the other nodes…
   · reach 10.0.0.4 (master), 10.0.0.5 (master), 10.0.0.6 (master), 10.0.0.7 (media) over SSH, with the login of --ssh
   …
   ✓ Check the other nodes
…
✔ deploy completed.
…
→ joining 10.0.0.4 as a master node (1 of 4)
…
✔ 10.0.0.4 joined the stack as a master node.
…
✔ every node is in the stack: 10.0.0.3 (master), and 10.0.0.4 (master), 10.0.0.5 (master), 10.0.0.6 (master), 10.0.0.7 (media)
```

`ov` checks every node first, and stops before installing anything if a node does not answer or a required port is closed. Then it installs the first master and joins the rest one by one, the masters first.

The services go on starting for a few minutes. This waits until the four masters, the Media Nodes and every service are ready:

```bash
cd my-stack
ov stack status --wait --wait-timeout 20m
```

The credentials are in `my-stack/openvidu-stack.yml`: keep the directory private.

### If a node fails to join { #if-a-node-fails-to-join }

The deploy stops at that node, and what joined stays. Fix the cause and run the same command again, from the same place or from inside `my-stack`: it joins only the nodes that are missing.

### Review the commands first { #other-ways-to-deploy }

To review every command before running it, use [`--mode assisted`](../../single-node/on-premises/install.md#assisted-mode). `ov` guarantees it only when you run its commands as it prints them.

## Configure your application { #configure-your-application }

Your application connects to OpenVidu with `LIVEKIT_URL`, `LIVEKIT_API_KEY` and `LIVEKIT_API_SECRET`. This prints the key and the secret, from the stack's directory:

```bash
ov stack config get livekit-api-key
ov stack config get livekit-api-secret
```

`LIVEKIT_URL` is your domain, as `wss://openvidu.example.com/` or `https://openvidu.example.com/` depending on the client library. For OpenVidu Meet and the V2 Compatibility API, see the credentials of a [Single Node](../../single-node/on-premises/install.md#configure-your-application).

## Operate the stack { #operate-the-stack }

### Check the services { #check-the-services }

This shows every node and service, and checks that OpenVidu works:

```bash
ov stack status
ov stack test
```

### Modules { #modules }

This lists the modules and which ones are on, then turns Ingress and V2 Compatibility on while the stack runs:

```bash
ov stack module ls
ov stack module add ingress
ov stack module add v2compatibility
```

`ov stack module rm <module>` turns one off. See [Enable and disable modules](../../how-to-guides/enable-disable-modules.md).

### Read the logs { #read-the-logs }

This follows the logs of one service, named as in `ov stack status` (the `ov-` prefix can go: `livekit-server`, `meet`, `egress`…):

```bash
ov stack logs <service> -f
```

Without a service, `ov stack logs -f` follows every service.

### Media Nodes and administration { #administration }

This adds one more Media Node:

```bash
ov stack join --ssh ubuntu@10.0.0.8 --as media
```

To take a Media Node out, destroy the stack or back it up, see [Administration](admin.md). To update it, see [Upgrade OpenVidu](../../upgrade.md).

Run these commands from the stack's directory. For everything else, see [Operate a stack](../../operations.md).
