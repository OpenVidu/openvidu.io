---
title: "Run OpenVidu locally with the OpenVidu CLI"
description: "Run a full OpenVidu deployment on your own machine with Docker, with certificates that let you test from other devices on your network."
---

# OpenVidu Local installation (Development)

--8<-- "self-hosting-cli/common/cli-chip.md"

Run OpenVidu on your own machine with **Docker Compose**, for development. You can use either edition, and test from other devices on your network with valid certificates.

!!! info "Windows and macOS"

    The OpenVidu CLI runs on Linux only. On Windows and macOS, use the [local deployment with Docker Compose](../self-hosting/local.md).

## Requirements

- [Docker :fontawesome-solid-external-link:{.external-link-icon}](https://docs.docker.com/engine/install/){:target="_blank"} installed and running, with the Compose plugin.
- About 1 GB of free memory, 2 CPU cores and a few GB of disk.
- The [OpenVidu CLI](install-cli.md#install-the-openvidu-cli).

## Deploy

Deploy from an empty directory:

```bash
mkdir openvidu-local && cd openvidu-local
ov stack deploy --environment local
```

When it finishes, `ov` prints the URLs and the credentials. These are the defaults:

| Service | URL | Credentials |
| --- | --- | --- |
| **OpenVidu (LiveKit) API** | `http://localhost:7880`, `ws://localhost:7880` | API key `devkey`, secret `secret` |
| **OpenVidu Meet** | [http://localhost:9080](http://localhost:9080){:target="_blank"} | User `admin`, password `admin`, API key `meet-api-key` |
| **OpenVidu Dashboard** | [http://localhost:7880/dashboard](http://localhost:7880/dashboard){:target="_blank"} | User `admin`, password `admin` |
| **MinIO** | [http://localhost:7880/minio-console](http://localhost:7880/minio-console){:target="_blank"} | User `minioadmin`, password `minioadmin` |

The files of the deployment are in `./openvidu-local-<name>`; the name is `stack1` unless you run `ov stack deploy <name>`.

### OpenVidu PRO locally

Add `--edition pro`. It needs **no license**:

```bash
mkdir labp-stack && cd labp-stack
ov stack deploy labp --environment local --edition pro
```

It runs in **evaluation mode**: at most 8 participants across all rooms and 5 minutes per room. Its OpenVidu Dashboard is the Community one.

!!! warning "One local OpenVidu runs at a time"

    Several local stacks can exist, but they use the **same ports**. `--free-ports` stops whatever containers are using them, and **so does `-y`**: do not use it if something else of yours runs on those ports.

## Configure your application

Your application connects to `ws://localhost:7880` (or `http://localhost:7880`, depending on the SDK) with the API key `devkey` and the secret `secret`.

To change the configuration, use [`ov stack config`](configuration/changing-config.md), or edit the files in `./openvidu-local-<name>/config` and run `ov stack deploy`. For example, to receive [webhooks](how-to-guides/enable-webhooks.md), add the URL of your application to the `webhook` section of `config/livekit.yaml`.

## Access from other devices on your network { #accessing-your-local-deployment-from-other-devices-on-your-network }

Browsers only allow the camera and microphone over HTTPS or on `localhost`. To test from a phone or another computer you need HTTPS with a valid certificate, and OpenVidu provides it with the domain `openvidu-local.dev`.

It is on by default: the deploy detects the private IP of your machine and prints the URLs. In them, the dots of the IP become dashes (`192.168.0.27` → `192-168-0-27`):

| | Local | From your network |
|---|---|---|
| OpenVidu (LiveKit) | `http://localhost:7880` | `https://192-168-0-27.openvidu-local.dev:7443` |
| Your app's frontend | `http://localhost:5080` | `https://192-168-0-27.openvidu-local.dev:5443` |
| Your app's backend | `http://localhost:6080` | `https://192-168-0-27.openvidu-local.dev:6443` |
| OpenVidu Meet | `http://localhost:9080` | `https://192-168-0-27.openvidu-local.dev:9443` |

If the detected IP is wrong, set it with `--lan-ip`. `--no-lan` keeps the stack on `localhost` only.

This snippet makes a web application work from both places:

```javascript
if (window.location.hostname === "localhost") {
  APPLICATION_SERVER_URL = "http://localhost:6080";
  OPENVIDU_URL = "ws://localhost:7880";
} else {
  APPLICATION_SERVER_URL = "https://" + window.location.hostname + ":6443";
  OPENVIDU_URL = "wss://" + window.location.hostname + ":7443";
}
```

## Operate the deployment

Run these commands from the stack's directory. For everything else, see [Operate a stack](operations.md).

### Show the published ports

See which ports the deployment uses:

```bash
ov stack ports
```

### Add and remove modules on the running stack

Only the new services start, and nothing else is touched. See [Enable and disable modules](how-to-guides/enable-disable-modules.md).

```bash
ov stack module add meet
ov stack module rm meet
```

### Read the logs

```bash
ov stack logs --tail 50
```

`-f` follows them, and the name of a service shows only that one: `ov stack logs livekit-server -f`.

### Destroy

Choose what happens to the data:

```bash
ov stack destroy --keep-data      # or --delete-data
```

With `--keep-data`, the next `ov stack deploy` brings everything back: recordings, rooms and configuration. `--delete-data` deletes it.

### Operate it by hand: assisted mode

`--mode assisted` writes the files and prints the command that starts them, so you run `docker compose` yourself:

```bash
ov stack deploy dev --environment local --mode assisted
```

To change the modules, keep using `ov stack module`.

## About `openvidu-local.dev` domain and SSL certificates

The certificate of `*.openvidu-local.dev` is public: anyone can have it. Use it only for development, and treat it as plain HTTP.

For production, see the [deployment types](../self-hosting/deployment-types.md#openvidu-single-node).
