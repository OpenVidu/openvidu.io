---
title: "Enable OpenVidu webhooks with the OpenVidu CLI"
description: "Send the events of your rooms, recordings and ingests to your application from a stack deployed with the OpenVidu CLI, editing its livekit.yaml."
---

# Enable Webhooks

--8<-- "self-hosting-cli/common/cli-chip.md"

Webhooks notify your application of what happens in OpenVidu.

## OpenVidu Server Configuration

From the stack's directory, edit `livekit.yaml`. The change is applied when you save:

```bash
ov stack config file edit livekit.yaml
```

Add your URL to the `urls` list of the `webhook` section:

```yaml
webhook:
    api_key: ${openvidu.LIVEKIT_API_KEY:?mandatory}
    urls:
    ...
        - https://<YOUR_WEBHOOK_URL>
```

## **PRO**{ .openvidu-tag .openvidu-pro-tag } V2 Compatibility Configuration

The V2 Compatibility module has its own webhook:

```bash
ov stack config set \
  v2compatibility.webhook.enabled=true \
  v2compatibility.webhook.endpoint=https://<YOUR_WEBHOOK_URL>
```

It sends every event. To choose them, or to add headers to the requests, set `v2compatibility.webhook.events` and `v2compatibility.webhook.headers`: see the [Configuration Reference](../configuration/reference.md#pro-v2compatibilityenv).

## Send Webhooks to a Local Application Server

OpenVidu cannot reach an application server that runs on your own machine. To receive its webhooks there, expose it to the internet:

<div class="grid-container" markdown>

<div class="grid-50" markdown>
![Unreachable local server](../../../assets/images/platform/self-hosting/how-to-guides/enable-webhooks/webhook-fail-light.svg#only-light){ loading=lazy }
![Unreachable local server](../../../assets/images/platform/self-hosting/how-to-guides/enable-webhooks/webhook-fail-dark.svg#only-dark){ loading=lazy }
/// caption
Unreachable local application server
///
</div>

<div class="grid-50" markdown>
![Reachable local server](../../../assets/images/platform/self-hosting/how-to-guides/enable-webhooks/webhook-success-light.svg#only-light){ loading=lazy }
![Reachable local server](../../../assets/images/platform/self-hosting/how-to-guides/enable-webhooks/webhook-success-dark.svg#only-dark){ loading=lazy }
/// caption
Reachable local application server
///
</div>

</div>

These tools give you a public URL for it: [VS Code port forwarding :fontawesome-solid-external-link:{.external-link-icon}](https://code.visualstudio.com/docs/debugtest/port-forwarding){:target="_blank"}, [Ngrok :fontawesome-solid-external-link:{.external-link-icon}](https://ngrok.com/){:target="_blank"}, [LocalTunnel :fontawesome-solid-external-link:{.external-link-icon}](https://localtunnel.github.io/www/){:target="_blank"}, [LocalXpose :fontawesome-solid-external-link:{.external-link-icon}](https://localxpose.io/){:target="_blank"} and [Zrok :fontawesome-solid-external-link:{.external-link-icon}](https://zrok.io/){:target="_blank"}.

Use that URL as [your webhook URL](#openvidu-server-configuration).
