---
title: "Monitor a stack and get alerts with the OpenVidu CLI"
description: "Enter Grafana, know which figures of your OpenVidu stack to look at, and get a message when the media server stops working."
---

# Monitor your stack and get alerts

--8<-- "self-hosting-cli/common/cli-chip.md"

Every stack on a server or a cloud comes with [Grafana](../../self-hosting/production-ready/observability/grafana-stack.md): it draws charts of what OpenVidu does and keeps the logs of its services. It is the module `observability`, on by default. A local stack does not have it.

## 1. Enter Grafana { #enter-grafana }

1. From [the stack's directory](../index.md#the-stack-directory), see its user and its password:

    ```bash
    cd my-stack
    ov stack config get grafana-admin-user
    ov stack config get grafana-admin-password
    ```

2. Open `https://openvidu.example.com/grafana/`, with your domain, and log in.

3. Go to **Dashboards**, and open the folder **OpenVidu**.

If it does not open, check that the module is on with `ov stack module ls`. This turns it on:

```bash
ov stack module add observability
```

## 2. What to look at { #what-to-look-at }

| To know… | Look at |
| --- | --- |
| How many rooms and participants there are | Dashboard **OpenVidu Server Metrics** |
| If the calls have good quality | The same dashboard: packet loss and quality score |
| Why something failed | Dashboard **OpenVidu Logs**: filter by service, room or text |
| If the disk is filling up | `ov stack status`, not Grafana. It warns from 85% |

## 3. Get a message when something fails { #get-an-alert }

This example tells you when the media server stops working. It has two parts: where to send the message, and when.

### Where to send the message { #contact-point }

In Grafana, go to **Alerting → Contact points** and create one. Choose its type:

- **Slack**, **Microsoft Teams**, **Telegram**, **Webhook** and others work at once: fill in the address that service gives you.
- **Email** needs a mail server first: see [Send alerts by email](#send-alerts-by-email).

Use **Test** to send yourself a message. Then go to **Alerting → Notification policies**, edit the default policy and choose your contact point.

### When to send it { #alert-rule }

Go to **Alerting → Alert rules** and create a rule:

1. **Name**: `Media server down`.
2. **Query**: choose the data source **Prometheus** and write this, which counts the media servers that are working:

    ```promql
    sum(up{job="openvidu"})
    ```

3. **Condition**: *is below* `1`. With several media nodes, use the number you expect.
4. **Folder** and **evaluation group**: create new ones, and evaluate every `1m`, with a pending period of `1m`.
5. **If there is no data**: choose **Alerting**. This is important: when the media server stops, its data disappears.
6. Save it.

### Check that it works { #check-the-alert }

Do this when nobody is using OpenVidu, because it cuts the rooms:

```bash
ov stack stop livekit-server
```

The message arrives in a few minutes. Start the service again, and a second message says that it is solved:

```bash
ov stack start livekit-server
```

!!! warning "What this alert does not see"

    - Grafana runs in the stack itself: if the server is off, nobody sends the message. Use also a service from outside that opens `https://openvidu.example.com` every few minutes.
    - On **High Availability** each master node has its own Grafana, and they do not share their alerts. See [its limitations](../../self-hosting/production-ready/observability/grafana-stack.md#limitations).

## Send alerts by email { #send-alerts-by-email }

Grafana needs the mail server it sends the messages with.

=== "OpenVidu **COMMUNITY**{ .openvidu-tag .openvidu-community-tag }"

    1. Open the configuration file of Grafana:

        ```bash
        ov stack config file edit grafana/grafana.env
        ```

    2. Add these lines at the end, with the data of your mail server, and save it:

        ```bash
        GF_SMTP_ENABLED=true
        GF_SMTP_HOST=smtp.example.com:587
        GF_SMTP_USER=alerts@example.com
        GF_SMTP_PASSWORD=<password>
        GF_SMTP_FROM_ADDRESS=alerts@example.com
        ```

    Only Grafana restarts. Then create the contact point, of type **Email**.

=== "OpenVidu **PRO**{ .openvidu-tag .openvidu-pro-tag }"

    That file cannot be edited on PRO. Use another type of contact point, such as Slack or a webhook.
