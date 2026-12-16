---
title: "Enable and disable modules with the OpenVidu CLI"
description: "Turn OpenVidu modules on or off on a running stack with the CLI, so a deployment runs only the services it needs, and let the data services follow."
---

# Enable and disable modules

--8<-- "self-hosting-cli/common/cli-chip.md"

A **module** is a feature of OpenVidu you can turn on or off while the stack runs. Nothing else is touched.

## Modules and services { #modules-and-services }

The modules are:

| Module | What you get | Services it runs |
| --- | --- | --- |
| `livekit-server` | The media server, always on | `ov-livekit-server` |
| `egress` | Recording and streaming out | `ov-egress` |
| `ingress` | RTMP and WHIP ingest | `ov-ingress` |
| `dashboard` | OpenVidu Dashboard at `/dashboard` | `ov-dashboard` |
| `meet` | [OpenVidu Meet](../../../meet/index.md) at `/meet` | `ov-meet` (it brings `egress`) |
| `observability` | Metrics, logs and the [Grafana stack](../../self-hosting/production-ready/observability/grafana-stack.md) | `grafana`, `loki`, `prometheus` or `mimir`, `alloy` |
| `v2compatibility` | The OpenVidu 2 REST API (**PRO**{ .openvidu-tag .openvidu-pro-tag } only) | `ov-v2compat` |

See which ones are on:

```bash
ov stack module ls
```

`selected` means you turned it on, and `dependency` that another module needs it.

Turn one on or off. `--dry-run` shows what would change:

```bash
ov stack module add meet
ov stack module rm meet
```

If another module is needed, it is turned on too. On PRO, follow the change with `ov stack status`.

### Data services follow the modules

`redis`, `mongodb` and `minio` start and stop with the modules that need them. **Their data is kept**: only `ov stack destroy --delete-data` deletes it.

## Agents { #agents }

An **agent** adds AI to the rooms, such as live captions:

```bash
ov stack agent ls
```

Turn one on or off:

```bash
ov stack agent enable speech-processing
ov stack agent disable speech-processing
```

The first start takes a while, because the image is large.

Each agent has a file with its configuration, `agent-<name>.yaml`:

- On **COMMUNITY**, in `config/` on the server. To add an agent of your own, add its file there.
- On a **local** stack, in the directory of the deployment.
- On **PRO**, in the stack: edit it with `ov stack config file edit agent-<name>.yaml`.

## Troubleshooting

On any problem, check these sections:

- [Config Troubleshooting](../configuration/changing-config.md#troubleshooting-configuration)
- [Status and health checks](../operations.md#status)
