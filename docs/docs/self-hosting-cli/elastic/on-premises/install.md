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

Install OpenVidu Elastic on your own Linux servers with **one command**. From your machine, `ov` checks every server over SSH, installs the Master Node and joins the Media Nodes to it. You add or remove Media Nodes later with the same tool.

=== "Architecture overview"

    This is what the deployment architecture looks like:

    ![OpenVidu Elastic On Premises](../../../../assets/images/platform/self-hosting/elastic/on-premises/elastic-architecture-light.svg#only-light){ .round-corners loading=lazy }
    ![OpenVidu Elastic On Premises](../../../../assets/images/platform/self-hosting/elastic/on-premises/elastic-architecture-dark.svg#only-dark){ .round-corners loading=lazy }

    - The Master Node acts as a load balancer, managing the traffic and distributing it among the Media Nodes and the services on the Master Node.
    - The Master Node runs Caddy as a Layer 4 (TURN with TLS and RTMPS) and Layer 7 (Dashboard, Meet, APIs) reverse proxy.
    - WebRTC traffic (SRTP/SCTP/STUN/TURN) is routed directly to the Media Nodes.

The Master Node runs the data tier (MinIO, Redis, MongoDB), Caddy, the Dashboard, OpenVidu Meet, the observability services and, when you add it, V2 Compatibility. Each Media Node runs OpenVidu Server PRO, Egress, Ingress when you add it, and the observability agents. A new stack runs the modules `egress`, `dashboard`, `meet` and `observability`; Ingress and V2 Compatibility are off until you [add them](#modules).

## Requirements { #requirements }

| Node | CPU | RAM | Disk |
| --- | --- | --- | --- |
| Master Node | 4 cores | 8 GB | 100 GB |
| Media Node (one or more) | 4 cores | 4 GB, or 8 GB if it records | |

- Linux on every machine (Ubuntu recommended). With [live captions](../../../ai/live-captions.md) from a local provider (`vosk` or `sherpa`), the nodes that run them need 8 to 16 GB.
- The nodes must reach each other on their private addresses, and accept the same SSH user, key and port.
- A domain pointing at the Master Node, a certificate and your license, as on a [Single Node](../../single-node/on-premises/install.md#requirements).

## Port rules { #port-rules }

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

Run the deploy from the directory where you keep your stacks: `ov stack deploy my-stack` creates `./my-stack`. Name the Master Node in `--ssh` and the Media Nodes in `--media-node`, by their addresses; `ov` reaches all of them with the user, key and port of `--ssh`.

This deploys an Elastic stack with one Master Node (`10.0.0.3`) and two Media Nodes, with a Let's Encrypt certificate:

```console
$ ov stack deploy my-stack --edition pro --environment on-premises --deployment-type elastic \
    --ssh ubuntu@10.0.0.3 --ssh-key ~/.ssh/id_ed25519 \
    --media-node 10.0.0.7,10.0.0.8 \
    --openvidu-pro-license <your-license> \
    --domain-name openvidu.example.com --certificate-type letsencrypt \
    --mode auto
the stack's directory: /home/ubuntu/my-stack

▶ Check the other nodes…
   · reach 10.0.0.7 (media), 10.0.0.8 (media) over SSH, with the login of --ssh
   …
   ✓ Check the other nodes
…
✔ deploy completed.
…
→ joining 10.0.0.7 as a media node (1 of 2)
…
✔ 10.0.0.7 joined the stack as a media node.
…
✔ every node is in the stack: 10.0.0.3 (master), and 10.0.0.7 (media), 10.0.0.8 (media)
```

`ov` checks every node first, and stops before installing anything if a node does not answer or a required port is closed. Then it installs the Master Node and joins the Media Nodes one by one.

The services go on starting for a few minutes. This waits until every node and service is ready:

```console
$ cd my-stack
$ ov stack status --wait --wait-timeout 20m
waiting for https://openvidu.example.com to be ready (Ctrl-C to stop)…
…
✔ my-stack is ready (https://openvidu.example.com)
```

The credentials are in `my-stack/openvidu-stack.yml`: keep the directory private.

### If a node fails to join { #if-a-node-fails-to-join }

The deploy stops at that node, and what joined stays. Fix the cause and run the same command again, from the same place or from inside `my-stack`: it joins only the nodes that are missing.

### Install on the servers themselves, or review the commands first { #other-ways-to-deploy }

- To review every command before running it, use [`--mode assisted`](../../single-node/on-premises/install.md#assisted-mode). `ov` guarantees it only when you run its commands as it prints them.
- To install without SSH, use [`--this-node`](../../single-node/on-premises/install.md#install-on-the-server-itself) on the master and then [join each media node](admin.md#add-a-media-node) from the machine itself.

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
ov stack join --ssh ubuntu@10.0.0.9 --as media
```

To take a Media Node out, destroy the stack or back it up, see [Administration](admin.md). To update it, see [Upgrade OpenVidu](../../upgrade.md).

Run these commands from the stack's directory. For everything else, see [Operate a stack](../../operations.md).
