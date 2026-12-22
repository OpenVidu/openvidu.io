---
title: "Run OpenVidu locally with the OpenVidu CLI"
description: "Run a full OpenVidu deployment on your own machine with Docker, with certificates that let you test from other devices on your network."
---

# OpenVidu Local installation (Development)

--8<-- "self-hosting-cli/common/cli-chip.md"

Run OpenVidu on your own machine with **Docker Compose**, for development. One command creates the stack's directory, deploys OpenVidu in it and prints the URLs and credentials. It runs either edition, and other devices on your network can reach it over HTTPS with valid certificates.

!!! info "Windows and macOS"

    The OpenVidu CLI runs on Linux only. On Windows and macOS, use the [local deployment with Docker Compose](../self-hosting/local.md).

## Requirements

- [Docker :fontawesome-solid-external-link:{.external-link-icon}](https://docs.docker.com/engine/install/){:target="_blank"} installed and running, with the Compose plugin.
- **Memory**: 2 GB free. The stack uses about 0.5 GB while idle, and each recording in progress adds about 0.65 GB.
- **CPU**: 2 cores. The stack barely uses CPU while idle; recordings are what need the cores.
- **Disk**: 8 GB free. The images take about 4.5 GB, and the first start downloads about 2 GB.
- The [OpenVidu CLI](install-cli.md#install-the-openvidu-cli).

These figures are for the [default modules](#modules). The speech processing agent adds 0.5 GB of memory and 3 GB of disk.

## Deploy

This deploys OpenVidu **COMMUNITY**{ .openvidu-tag .openvidu-community-tag } on your machine. `ov` creates the directory `my-stack` where you run it, and the stack lives there:

```console
$ ov stack deploy my-stack
the stack's directory: /home/ubuntu/my-stack
discovered private IP 192.168.0.27 for LAN access
materializing the deployment into /home/ubuntu/my-stack and starting it (it downloads 9 images first)…
wrote spec to openvidu-stack.yml
✓ docker compose up -d --remove-orphans
✔ OpenVidu compose deployment started in /home/ubuntu/my-stack
✔ stack "my-stack" recorded in /home/ubuntu/my-stack
  OpenVidu Meet API: https://192-168-0-27.openvidu-local.dev:9443
waiting for OpenVidu to be ready (Ctrl-C to stop waiting; the deployment keeps running)…

====================================================
🎉 OpenVidu is ready! 🎉
====================================================
…
----------------- LiveKit Server API ---------------
  - Access from this machine:
      - http://localhost:7880
      - ws://localhost:7880
  - Access from other devices in your LAN:
      - https://192-168-0-27.openvidu-local.dev:7443
      - wss://192-168-0-27.openvidu-local.dev:7443
  - Credentials:
      - API Key:    devkey
      - API Secret: secret
…
```

The first run downloads about 1.9 GB of images; later deploys start in seconds.

This deploys OpenVidu **PRO**{ .openvidu-tag .openvidu-pro-tag } instead. It needs no license, and runs in **evaluation mode**: at most 8 participants across all rooms, and 5 minutes per room.

```bash
ov stack deploy my-stack --edition pro
```

To run OpenVidu PRO without those limits, you need a license, which comes with an [OpenVidu account :fontawesome-solid-external-link:{.external-link-icon}](../../account.md){:target="_blank"}, and a [Single Node](single-node/index.md), [Elastic](elastic/index.md) or [High Availability](ha/index.md) deployment.

Either way, these are the services and their URLs:

| Service | From this machine | From other devices on your network | Credentials |
| --- | --- | --- | --- |
| **OpenVidu (LiveKit) API** | `http://localhost:7880`, `ws://localhost:7880` | `https://192-168-0-27.openvidu-local.dev:7443` | API key `devkey`, secret `secret` |
| **OpenVidu Meet** | [http://localhost:9080](http://localhost:9080){:target="_blank"} | `https://192-168-0-27.openvidu-local.dev:9443` | User `admin`, password `admin`, API key `meet-api-key` |
| **OpenVidu Dashboard** | [http://localhost:7880/dashboard](http://localhost:7880/dashboard){:target="_blank"} | | User `admin`, password `admin` |
| **MinIO** | [http://localhost:7880/minio-console](http://localhost:7880/minio-console){:target="_blank"} | | User `minioadmin`, password `minioadmin` |

On PRO, the API for OpenVidu 2 applications (V2 compatibility) also answers on `http://localhost:4443`.

!!! warning "One local OpenVidu per machine"

    Local stacks use the same ports, so one exists on a machine at a time. Deploying a second one is refused, and the error names the directory of the first: remove it with `ov stack destroy` from there.

## Configure your application

Your application connects to OpenVidu at `ws://localhost:7880` (or `http://localhost:7880`, depending on the SDK), with the API key `devkey` and the secret `secret`.

### Access from other devices on your network { #accessing-your-local-deployment-from-other-devices-on-your-network }

Browsers only give a page the camera and the microphone over HTTPS, or on `localhost`. To test from a phone or another computer, the local deployment serves everything over HTTPS with a valid certificate for the domain `openvidu-local.dev`:

- **The domain points to your machine.** `192-168-0-27.openvidu-local.dev` resolves to `192.168.0.27`: the dots of your private IP become dashes. `ov` detects the IP when it deploys and prints these URLs.
- **Each service has an HTTPS port.** The stack's proxy listens on them and forwards to the services, and to **your application** when it runs on the usual ports:

    | | From this machine | From your network |
    | --- | --- | --- |
    | OpenVidu (LiveKit) | `http://localhost:7880` | `https://192-168-0-27.openvidu-local.dev:7443` |
    | Your app's frontend | `http://localhost:5080` | `https://192-168-0-27.openvidu-local.dev:5443` |
    | Your app's backend | `http://localhost:6080` | `https://192-168-0-27.openvidu-local.dev:6443` |
    | OpenVidu Meet | `http://localhost:9080` | `https://192-168-0-27.openvidu-local.dev:9443` |

- **The detected IP may be the wrong one**, for example with a VPN or several network cards. Deploy with `--lan-ip <your IP>` to set it, on the first deploy or on a later one. `--no-lan` keeps the stack on `localhost` only.

So a web application needs to know where it was opened from. This snippet picks the URLs of your backend and of OpenVidu from the address in the browser: on `localhost` it talks to the plain ports; from another device, the page was opened at `https://<ip>.openvidu-local.dev:5443`, and it talks to the backend and to OpenVidu through their HTTPS ports on the same host:

```javascript
if (window.location.hostname === "localhost") {
  APPLICATION_SERVER_URL = "http://localhost:6080";
  OPENVIDU_URL = "ws://localhost:7880";
} else {
  APPLICATION_SERVER_URL = "https://" + window.location.hostname + ":6443";
  OPENVIDU_URL = "wss://" + window.location.hostname + ":7443";
}
```

!!! warning "The certificate of `openvidu-local.dev` is public"

    Anyone can have the certificate of `*.openvidu-local.dev`, so treat this HTTPS as plain HTTP: use it for development only. For production, see the [deployment types](../self-hosting/deployment-types.md#openvidu-single-node).

## Change the configuration

The configuration of the stack is in `my-stack/config/`: its values in `openvidu.yaml`, and one file per service (`livekit.yaml`, `egress.yaml`, `meet.env`…). Change a value with [`ov stack config`](configuration/changing-config.md), which restarts only the services it affects:

```bash
ov stack config set <key>=<value>
```

Or edit the files and run `ov stack deploy` again. For example, to receive [webhooks](how-to-guides/enable-webhooks.md) in your application, add its URL to the `webhook` section of `config/livekit.yaml`.

## Modules { #modules }

A local stack starts with the modules `egress`, `dashboard` and `meet`, plus `v2compatibility` on **PRO**{ .openvidu-tag .openvidu-pro-tag }. `ingress` (RTMP and WHIP input) is off. This lists them:

```console
$ ov stack module ls
MODULE           ENABLED   ROLE
livekit-server   yes       base
egress           yes       selected
ingress          no        off
dashboard        yes       selected
meet             yes       selected
```

These add and remove modules on the running stack: only the services of that module start or stop.

```bash
ov stack module add ingress
ov stack module rm meet
```

What each module downloads, and the memory it takes while idle:

| Module | What it adds | Download | Memory |
| --- | --- | --- | --- |
| Media server (always on) | OpenVidu Server and the proxy | 80 MB (COMMUNITY), 125 MB (PRO) | 40 MB |
| `egress` | Recording and streaming, plus Redis and MinIO | 1.4 GB | 140 MB, plus about 650 MB for each recording in progress |
| `dashboard` | OpenVidu Dashboard, plus MongoDB and Redis | 350 MB | 220 MB |
| `meet` | OpenVidu Meet, plus MongoDB; it needs `egress` | 300 MB on top of `egress` | 250 MB on top of `egress` |
| `ingress` (off) | RTMP and WHIP input, plus Redis | 95 MB with `egress` (375 MB without it) | 30 MB |
| `v2compatibility` (PRO) | The OpenVidu 2 API, plus Redis | 100 MB | 65 MB |
| Speech processing agent (off) | Live captions, with the model running on your machine | 0.9 GB | 450 MB |

Redis, MinIO and MongoDB are downloaded and run once, whichever modules need them, so a module costs less when another one already brought them. The speech processing agent is not a module: turn it on with `ov stack agent enable speech-processing`. See [Enable and disable modules](how-to-guides/enable-disable-modules.md).

## Operate the stack

### Read the logs

```bash
ov stack logs -f          # every service
ov stack logs meet -f     # one service
```

### Show the published ports

```bash
ov stack ports
```

### Destroy

Choose what happens to the data:

```bash
ov stack destroy --keep-data      # or --delete-data
```

With `--keep-data`, the next `ov stack deploy` brings everything back: recordings, rooms and configuration. While that data is kept, a new stack with the same name in another directory is refused. `--delete-data` deletes the data and the deployment's files; `openvidu-stack.yml` stays in the directory.

Run these commands from the stack's directory (`cd my-stack`). For everything else, see [Operate a stack](operations.md).
