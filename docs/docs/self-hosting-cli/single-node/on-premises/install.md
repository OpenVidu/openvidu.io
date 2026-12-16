---
title: "Install OpenVidu Single Node on-premises with the CLI"
description: "Deploy OpenVidu Single Node COMMUNITY or PRO on your own Linux servers with the OpenVidu CLI, over SSH or on the machine itself."
---

# OpenVidu Single Node installation: On-premises

<div class="provider-chip" markdown>

:material-server:{ .provider-chip-icon } On-premises

</div>

--8<-- "self-hosting-cli/common/cli-chip.md"

Install OpenVidu on your own Linux server with one command, over SSH or on the server itself.

--8<-- "self-hosting-cli/common/single-node-pro-license-intro.md"

=== "Architecture overview"

    This is what the deployment architecture looks like:

    ![OpenVidu Single Node On Premises Architecture](../../../../assets/images/platform/self-hosting/single-node/on-premises/single-node-architecture-light.svg#only-light){ .round-corners loading=lazy }
    ![OpenVidu Single Node On Premises Architecture](../../../../assets/images/platform/self-hosting/single-node/on-premises/single-node-architecture-dark.svg#only-dark){ .round-corners loading=lazy }

All services are deployed on a single machine, which includes:

- **OpenVidu Server (LiveKit compatible)**.
- **Ingress** and **Egress** services.
- **OpenVidu Dashboard**, a web application interface to visualize your Rooms, Ingress, and Egress services.
- **MinIO** as an S3 storage service for recordings.
- **Redis** as a shared database for OpenVidu Server and Ingress/Egress services.
- **MongoDB** as a database for storing analytics and monitoring data.
- **Caddy** as a reverse proxy. It can be deployed with self-signed certificates, Let's Encrypt certificates, or custom certificates.
- **[OpenVidu Meet](../../../../meet/index.md)**, an optional high-quality video calling service.
- **Grafana, Mimir, Alloy, and Loki (Observability module)** form an optional observability stack for monitoring, allowing you to keep track of logs and deployment statistics for OpenVidu.
- **OpenVidu V2 Compatibility (v2compatibility module)** **PRO**{ .openvidu-tag .openvidu-pro-tag } is an optional service that provides an API designed to maintain compatibility for applications developed with OpenVidu version 2.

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

Check the ports before deploying. The most common problem is an OpenVidu that looks healthy but has no audio or video, because UDP does not reach the server:

```console
$ ov stack check-ports --ssh ubuntu@<server> --ssh-key ~/.ssh/id_ed25519 --domain-name openvidu.example.com
…
  ✓ 443/tcp           open
  ! 50000-60000/udp   dropped · host-firewall
      fix (on the node): sudo ufw allow 50000:60000/udp
```

`ov` prints the command that fixes it, and never changes your firewall. Every deploy runs this check too.

## Deploy

Deploy from an empty directory. These examples use Let's Encrypt:

=== "OpenVidu **COMMUNITY**{ .openvidu-tag .openvidu-community-tag }"

    ```bash
    mkdir ov-ce && cd ov-ce
    ov stack deploy web --environment on-premises \
      --ssh ubuntu@<server> --ssh-key ~/.ssh/id_ed25519 \
      --domain-name openvidu.example.com --certificate-type letsencrypt \
      --mode auto
    ```

    The deploy ends when OpenVidu is ready, and prints its URL. The credentials are in `openvidu-stack.yml`: keep it private.

=== "OpenVidu **PRO**{ .openvidu-tag .openvidu-pro-tag }"

    ```bash
    mkdir ov-pro && cd ov-pro
    ov stack deploy prod --environment on-premises \
      --edition pro --openvidu-pro-license <your-license> \
      --ssh ubuntu@<server> --ssh-key ~/.ssh/id_ed25519 \
      --domain-name openvidu.example.com --certificate-type letsencrypt \
      --mode auto
    ```

    Then wait until every service is ready:

    ```bash
    ov stack status --wait --wait-timeout 15m
    ```

### The port preflight { #the-port-preflight }

If a **required** port is closed, the deploy stops before installing anything and prints the command that opens it:

```text
PORT      SCOPE   LEVEL     STATE   TO OPEN
443/tcp   public  required  closed  sudo ufw allow 443/tcp
```

Run it on the server and deploy again. With a **recommended** port it only warns. `--skip-port-check` skips the check.

### Deploying again { #deploying-again }

Deploying again keeps the data and the credentials. On COMMUNITY it writes `docker-compose.yaml` and `config/` again, and keeps your `docker-compose.override.yaml`.

If the server runs another OpenVidu stack, destroy that one first. If it was installed with `install.sh`, [convert it](../../upgrade.md#migrate-a-deployment-installed-by-installsh).

## Install on the server itself { #install-on-the-server-itself }

[Install `ov`](../../install-cli.md#install-the-openvidu-cli) on the server and use **`--this-node`** instead of `--ssh`:

```bash
sudo ov stack deploy web --environment on-premises --this-node \
  --domain-name openvidu.example.com --certificate-type letsencrypt --mode auto
```

The stack is in `/opt/openvidu/stack`, and `sudo ov stack status` works from any directory of the server.

## Assisted mode: run the commands yourself { #assisted-mode }

Add `--mode assisted` to any deploy. `ov` writes the files and prints every command, for you to review and run:

```bash
ov stack deploy web --environment on-premises --ssh ubuntu@<server> --ssh-key ~/.ssh/id_ed25519 \
  --domain-name openvidu.example.com --certificate-type selfsigned --mode assisted
```

=== "OpenVidu **COMMUNITY**{ .openvidu-tag .openvidu-community-tag }"

    The first line of each block says where to run it: `# on this machine`, or `# on the node, as root`. Run all of them, because the last ones register the stack in your directory.

=== "OpenVidu **PRO**{ .openvidu-tag .openvidu-pro-tag }"

    Run all of them on your machine. The last two register the stack in your directory.

## Configure your application to use the deployment

Your application needs `LIVEKIT_URL`, `LIVEKIT_API_KEY` and `LIVEKIT_API_SECRET`:

```bash
ov stack config get livekit-api-key
ov stack config get livekit-api-secret
```

`LIVEKIT_URL` is your domain, as `wss://yourdomain.example.io/` or `https://yourdomain.example.io/` depending on the client library.

- For the **OpenVidu Meet** REST API and Embedded, the key is `ov stack config get meet-initial-api-key`. The administrator is `admin`.
- For the **OpenVidu V2 Compatibility** API, on PRO, the user is `OPENVIDUAPP` and the password `LIVEKIT_API_SECRET`.

## Next steps

- [Build your app](../../../build-your-app/index.md) against it, or follow a [tutorial](../../../tutorials/application-server/index.md).
- [Administer the deployment](admin.md): status, logs, the health check, start and stop.
- [Change the configuration](../../configuration/changing-config.md) or [the modules](../../how-to-guides/enable-disable-modules.md).
- [Update the deployment](../../upgrade.md).
