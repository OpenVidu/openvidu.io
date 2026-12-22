---
title: "Install OpenVidu Single Node on-premises with the CLI"
description: "Deploy OpenVidu Single Node COMMUNITY or PRO on your own Linux servers with the OpenVidu CLI, over SSH or on the machine itself."
---

# OpenVidu Single Node installation: On-premises

<div class="provider-chip" markdown>

:material-server:{ .provider-chip-icon } On-premises

</div>

--8<-- "self-hosting-cli/common/cli-chip.md"

Install OpenVidu on your own Linux server with one command, from your machine over SSH or on the server itself. `ov` installs everything OpenVidu needs, generates the credentials, starts OpenVidu and waits until it answers. Then you operate the stack with the same tool.

--8<-- "self-hosting-cli/common/single-node-pro-license-intro.md"

=== "Architecture overview"

    This is what the deployment architecture looks like:

    ![OpenVidu Single Node On Premises Architecture](../../../../assets/images/platform/self-hosting/single-node/on-premises/single-node-architecture-light.svg#only-light){ .round-corners loading=lazy }
    ![OpenVidu Single Node On Premises Architecture](../../../../assets/images/platform/self-hosting/single-node/on-premises/single-node-architecture-dark.svg#only-dark){ .round-corners loading=lazy }

All services are deployed on a single machine, which includes:

- **OpenVidu Server (LiveKit compatible)**.
- **Egress**, to record and stream rooms.
- **OpenVidu Dashboard**, a web application interface to visualize your Rooms, Ingress, and Egress services.
- **MinIO** as an S3 storage service for recordings.
- **Redis** as a shared database for OpenVidu Server and Ingress/Egress services.
- **MongoDB** as a database for storing analytics and monitoring data.
- **Caddy** as a reverse proxy. It can be deployed with self-signed certificates, Let's Encrypt certificates, or custom certificates.
- **[OpenVidu Meet](../../../../meet/index.md)**, a high-quality video calling service.
- **Grafana, Loki, Alloy and Prometheus, or Mimir on PRO (observability module)**, an observability stack for monitoring, allowing you to keep track of logs and deployment statistics for OpenVidu.
- **Ingress (ingress module)**, an optional service that brings RTMP and WHIP streams into rooms.
- **OpenVidu V2 Compatibility (v2compatibility module)** **PRO**{ .openvidu-tag .openvidu-pro-tag } is an optional service that provides an API designed to maintain compatibility for applications developed with OpenVidu version 2.

A new stack runs the modules `egress`, `dashboard`, `meet` and `observability`. Ingress and V2 Compatibility are off until you [add them](#modules).

## Requirements { #requirements }

- One **Linux server** (Ubuntu recommended) with 4 CPU cores and, to record, 100 GB of disk:

    | | Minimum RAM | Recommended |
    | --- | --- | --- |
    | COMMUNITY | 4 GB | |
    | PRO | 8 GB | 16 GB |

    With [live captions](../../../ai/live-captions.md) from a local provider (`vosk` or `sherpa`), use 8 to 16 GB.

- A user with `sudo` on the server, reachable over SSH. `ov` installs everything else.
- A **domain** pointing at the server, and a **certificate**:
    - `letsencrypt` or `zerossl`: free and automatic. **Port 80 must be open** to the internet.
    - `owncert`: your own, with `--owncert-public-key` and `--owncert-private-key`.
    - `selfsigned`: only for testing.

    Without a domain, a server with a public IPv4 address uses an `sslip.io` name.

- The [ports OpenVidu needs](#port-rules) open.
- The [OpenVidu CLI](../../install-cli.md#install-the-openvidu-cli) on the machine you deploy from.
- For PRO, your **license**: [create an OpenVidu account :fontawesome-solid-external-link:{.external-link-icon}](../../../../account.md){:target="_blank"} to get one, with a 15-day free trial.

## Port rules { #port-rules }

Open these inbound ports in your firewall:

=== "OpenVidu **COMMUNITY**{ .openvidu-tag .openvidu-community-tag }"

    | Port | Scope | Level | Description |
    | --- | --- | --- | --- |
    | `443/tcp` | public | required | Caddy: LiveKit API, OpenVidu Dashboard, OpenVidu Meet, WHIP API, TURN with TLS, custom layouts. |
    | `443/udp` | public | recommended | OpenVidu LiveKit Server: STUN/TURN over UDP. |
    | `80/tcp` | public | recommended | Caddy: HTTP-to-HTTPS redirect and Let's Encrypt validation. |
    | `50000-60000/udp` | public | recommended | OpenVidu LiveKit Server: WebRTC media over UDP. |
    | `7881/tcp` | public | recommended | OpenVidu LiveKit Server: WebRTC media over TCP (fallback when UDP is blocked). |
    | `22/tcp` | admin | required | SSH: the port `ov` administers the stack through. |

=== "OpenVidu **PRO**{ .openvidu-tag .openvidu-pro-tag }"

    | Port | Scope | Level | Description |
    | --- | --- | --- | --- |
    | `443/tcp` | public | required | Caddy: LiveKit API, OpenVidu Dashboard, OpenVidu Meet, WHIP API, TURN with TLS, custom layouts. |
    | `443/udp` | public | recommended | OpenVidu LiveKit Server: STUN/TURN over UDP. |
    | `80/tcp` | public | recommended | Caddy: HTTP-to-HTTPS redirect and Let's Encrypt validation. |
    | `50000-60000/udp` | public | recommended | OpenVidu LiveKit Server: WebRTC media over UDP. |
    | `7881/tcp` | public | recommended | OpenVidu LiveKit Server: WebRTC media over TCP (fallback when UDP is blocked). |
    | `6443/tcp` | admin | required | Stack remote admin control protocol: the port your machine administers the PRO stack through. |
    | `22/tcp` | admin | required | SSH: the port `ov` reaches the node through to install it. |

    The firewall of the server must also allow the internal networks `10.42.0.0/16` and `10.43.0.0/16`.

With the `ingress` module, also open `1935/tcp` (RTMP) and `7885/udp` (WHIP).

## Check the ports first { #check-the-ports }

The most common problem is an OpenVidu that looks healthy but has no audio or video, because UDP does not reach the server. This checks the ports of the server before deploying anything:

```console
$ ov stack check-ports --ssh ubuntu@<server> --ssh-key ~/.ssh/id_ed25519 --domain-name openvidu.example.com
…
  ✓ 443/tcp           open
  ! 50000-60000/udp   dropped · host-firewall
      fix (on the node): sudo ufw allow 50000:60000/udp
```

`ov` prints the command that fixes it, and never changes your firewall.

Every deploy runs this check too. If a **required** port is closed, the deploy stops before installing anything and prints the rule that opens it; a **recommended** port only warns. `--skip-port-check` skips the check.

## Deploy { #deploy }

Run the deploy from the directory where you keep your stacks: `ov stack deploy my-stack` creates `./my-stack`, and the stack's configuration and credentials go there. These examples use a Let's Encrypt certificate.

=== "OpenVidu **COMMUNITY**{ .openvidu-tag .openvidu-community-tag }"

    This deploys OpenVidu COMMUNITY on the server, on Docker Compose. `ov` installs Docker if the server has none, writes OpenVidu to `/opt/openvidu`, starts it and waits until it answers:

    ```console
    $ ov stack deploy my-stack --environment on-premises \
        --ssh ubuntu@<server> --ssh-key ~/.ssh/id_ed25519 \
        --domain-name openvidu.example.com --certificate-type letsencrypt \
        --mode auto
    …
    ✓ [<server> single] docker compose --env-file data/runtime/compose.env pull --quiet
    ✓ [<server> single] systemctl restart openvidu
    deploy completed successfully
    …
    waiting for OpenVidu to be ready on the node (Ctrl-C to stop waiting; the deployment keeps running)…
    …
    ✔ OpenVidu is ready at https://openvidu.example.com (caddy, openvidu, dashboard, meet, grafana)
    ```

=== "OpenVidu **PRO**{ .openvidu-tag .openvidu-pro-tag }"

    This deploys OpenVidu PRO on the server. `ov` prepares it with the OpenVidu node agent and installs OpenVidu, which runs on Kubernetes:

    ```console
    $ ov stack deploy my-stack --environment on-premises \
        --edition pro --openvidu-pro-license <your-license> \
        --ssh ubuntu@<server> --ssh-key ~/.ssh/id_ed25519 \
        --domain-name openvidu.example.com --certificate-type letsencrypt \
        --mode auto
    the stack's directory: /home/ubuntu/my-stack
    ▶ Connect to the VM…
       · open an SSH session and check root/sudo access
       ✓ Connect to the VM

    ▶ Check the inbound ports…
       ✓ Check the inbound ports

    ▶ Install the OpenVidu node agent…
       · upload the OpenVidu node-agent installer
       · run the node agent installer
       ✓ Install the OpenVidu node agent

    ▶ Deploy OpenVidu…
       …
       ✓ Deploy OpenVidu
    …
    ✔ deploy completed.
    ```

    The services go on starting for a few minutes. This waits until every one is ready:

    ```bash
    cd my-stack
    ov stack status --wait --wait-timeout 15m
    ```

The credentials are in `my-stack/openvidu-stack.yml`: keep the directory private.

### Install on the server itself { #install-on-the-server-itself }

To deploy without SSH, [install `ov`](../../install-cli.md#install-the-openvidu-cli) on the server and use **`--this-node`** instead of `--ssh`. This deploys OpenVidu on the machine you run it on:

```bash
sudo ov stack deploy my-stack --environment on-premises --this-node \
  --domain-name openvidu.example.com --certificate-type letsencrypt --mode auto
```

The stack is in `/opt/openvidu/stack`, not in `./my-stack`, and `sudo ov stack status` works from any directory of the server.

### Assisted mode: run the commands yourself { #assisted-mode }

With `--mode assisted`, `ov` changes nothing on the server: it writes the files and prints every command, for you to review and run. This prints the commands of the COMMUNITY deploy above:

```bash
ov stack deploy my-stack --environment on-premises \
  --ssh ubuntu@<server> --ssh-key ~/.ssh/id_ed25519 \
  --domain-name openvidu.example.com --certificate-type letsencrypt \
  --mode assisted
```

Run all of them, in order: the last ones register the stack in `./my-stack`.

=== "OpenVidu **COMMUNITY**{ .openvidu-tag .openvidu-community-tag }"

    The first line of each block says where to run it: `# on this machine`, or `# on the node, as root`.

=== "OpenVidu **PRO**{ .openvidu-tag .openvidu-pro-tag }"

    Run all of them on your machine. They need `ssh`, `scp` and `ov`.

!!! warning "Assisted mode works when you follow its commands"

    `ov` guarantees an assisted deploy only when you run the commands it prints, as it prints them. If you skip one, change one or modify things by hand, the stack may not work.

### Deploying again { #deploying-again }

Run the same command again, from the same place or from inside `my-stack`, to deploy the stack again. It keeps the data and the credentials. On COMMUNITY it writes `docker-compose.yaml` and `config/` again, and keeps your `docker-compose.override.yaml`.

If the server runs another OpenVidu stack, destroy that one first. If it was installed with `install.sh`, [convert it](../../upgrade.md#migrate-a-deployment-installed-by-installsh).

## Configure your application { #configure-your-application }

Your application connects to OpenVidu with `LIVEKIT_URL`, `LIVEKIT_API_KEY` and `LIVEKIT_API_SECRET`. This prints the key and the secret, from the stack's directory:

```bash
cd my-stack
ov stack config get livekit-api-key
ov stack config get livekit-api-secret
```

`LIVEKIT_URL` is your domain, as `wss://openvidu.example.com/` or `https://openvidu.example.com/` depending on the client library.

- For the **OpenVidu Meet** REST API and Embedded, the key is `ov stack config get meet-initial-api-key`. The administrator is `admin`, with the password `ov stack config get meet-initial-admin-password`.
- For the **OpenVidu V2 Compatibility** API, on PRO with the `v2compatibility` module, the user is `OPENVIDUAPP` and the password `LIVEKIT_API_SECRET`.

To change the configuration of the stack, see [How to change OpenVidu configuration](../../configuration/changing-config.md). To build your application, see [Build your app](../../../build-your-app/index.md) or follow a [tutorial](../../../tutorials/application-server/index.md).

## Operate the stack { #operate-the-stack }

### Check the services { #check-the-services }

This shows the state of every service, and checks that OpenVidu works:

```bash
ov stack status
ov stack test
```

### Modules { #modules }

This lists the modules and which ones are on, then turns Ingress on and observability off, while the stack runs. Only the services involved restart:

```bash
ov stack module ls
ov stack module add ingress
ov stack module rm observability
```

On PRO, `ov stack module add v2compatibility` turns V2 Compatibility on. See [Enable and disable modules](../../how-to-guides/enable-disable-modules.md).

### Read the logs { #read-the-logs }

This follows the logs of one service, named as in `ov stack status` (the `ov-` prefix can go: `livekit-server`, `meet`, `egress`…):

```bash
ov stack logs <service> -f
```

Without a service, `ov stack logs -f` follows every service.

### Administration { #administration }

To operate the stack from another machine, destroy it or back it up, see [Administration](admin.md). To update it, see [Upgrade OpenVidu](../../upgrade.md).

Run these commands from the stack's directory. For everything else, see [Operate a stack](../../operations.md).
