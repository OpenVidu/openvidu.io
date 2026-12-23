---
title: "First steps after deploying with the OpenVidu CLI"
description: "You have just deployed OpenVidu: check that it works, enter OpenVidu Meet and the Dashboard, connect your application, and protect your stack."
---

# First steps after installing

--8<-- "self-hosting-cli/common/cli-chip.md"

Your stack is deployed. This page takes you from there to a stack that you know works, that your application can use and that you can recover if something goes wrong. It takes about 15 minutes.

Run every command from [the stack's directory](index.md#the-stack-directory):

```bash
cd my-stack
```

The examples use the domain `openvidu.example.com`: change it for yours. A [local stack](local.md#deploy) has other addresses and passwords, which the deploy prints.

## 1. Check that it works { #check-that-it-works }

Wait until every service is ready. After the first deploy it can take some minutes:

```bash
ov stack status --wait --wait-timeout 15m
```

Then check the stack. Every line must have a `✓`:

```console
$ ov stack test
✓ openvidu-active    10.0.0.3   active
✓ 12/12 services ready
all 2 check(s) passed
```

If not, see [Something does not work](troubleshooting.md).

## 2. Make a test call { #make-a-test-call }

1. See the password of OpenVidu Meet:

    ```bash
    ov stack config get meet-initial-admin-password
    ```

2. Open `https://openvidu.example.com/meet` in your browser, and log in with the user `admin` and that password.
3. Create a room, and join it.
4. Join the same room from **another device on another network**, for example your phone without Wi-Fi.

If you see and hear yourself on both, OpenVidu is reachable from the internet. If you enter the room but there is no audio or video, a port is closed: see [There is no audio or video](troubleshooting.md#there-is-no-audio-or-video).

!!! tip "Change the password"

    It is the first one, created by the deploy. Change it inside OpenVidu Meet. After that, `config get` keeps showing the old one.

## 3. Open the Dashboard { #open-the-dashboard }

OpenVidu Dashboard shows your rooms, with their participants and statistics. Your test call is already there.

1. See its user and its password:

    ```bash
    ov stack config get dashboard-admin-user
    ov stack config get dashboard-admin-password
    ```

2. Open `https://openvidu.example.com/dashboard/`.

For the charts of the server and the logs of every service, open Grafana, at `https://openvidu.example.com/grafana/`. Its user and password are `grafana-admin-user` and `grafana-admin-password`.

## 4. Connect your application { #connect-your-application }

Your application needs three values. The first one is your domain, `wss://openvidu.example.com`. These are the other two:

```bash
ov stack config get livekit-api-key
ov stack config get livekit-api-secret
```

Keep the secret in your server: never put it in a web page or in a mobile app. Then [build your app](../build-your-app/index.md), or start from a [tutorial](../tutorials/application-server/index.md).

## 5. Protect your stack { #protect-your-stack }

- **Keep the stack's directory private.** `openvidu-stack.yml` has every password of the stack.
- **Keep a copy of it somewhere safe.** If you lose it, you can [create it again](troubleshooting.md#i-lost-the-directory), but on a cloud only a stack deployed with `--remote-state` recovers everything.
- **Back up the data.** The recordings and the users of OpenVidu Meet are on the server, not in that directory. Choose a method in [Backup and restore](how-to-guides/backup-and-restore.md), and try to restore it once before you need it.
- **Get a message when something fails.** See [Monitor your stack and get alerts](how-to-guides/monitor-and-alerts.md).

## What next? { #what-next }

| I want to… | Go to |
| --- | --- |
| Know the everyday commands | [Operate a stack](operations.md) |
| Change the domain, a password or a file | [How to change OpenVidu configuration](configuration/changing-config.md) |
| Turn a feature on or off | [Enable and disable modules](how-to-guides/enable-disable-modules.md) |
| Install a new version | [Upgrade OpenVidu](upgrade.md) |
| Fix something | [Something does not work](troubleshooting.md) |
