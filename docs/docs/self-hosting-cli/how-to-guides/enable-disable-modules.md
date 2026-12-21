---
title: "Enable and disable modules with the OpenVidu CLI"
description: "The OpenVidu modules a stack runs by default, and how to list them and turn them on or off on a running stack with the OpenVidu CLI."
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

## What runs by default { #default-modules }

A new stack starts with these modules:

| Deployment | Modules |
| --- | --- |
| Single Node, Elastic and High Availability, on your servers or on a cloud | `egress`, `dashboard`, `meet` and `observability` |
| Local | `egress`, `dashboard` and `meet`, plus `v2compatibility` on PRO |

`ingress` is off, because few applications ingest RTMP or WHIP streams. The defaults only apply to the first deploy: deploying again, updating or converting a deployment keeps the modules it runs.

## List, add and remove modules { #list-add-remove }

This lists the modules and whether each one is on:

```console
$ ov stack module ls
MODULE           ENABLED   ROLE
livekit-server   yes       base
egress           yes       selected
…
```

`base` always runs, `selected` is a module you turned on, `dependency` one that another module needs, and `off` one that does not run. On PRO, the last column lists what each module needs instead.

This turns Ingress on, and off again. `--dry-run` shows what would change:

```bash
ov stack module add ingress
ov stack module rm ingress
```

If the module needs another one, that one is turned on too. On PRO, follow the change with `ov stack status`.

### Data services follow the modules

On PRO and on a local stack, `redis`, `mongodb` and `minio` start and stop with the modules that need them. On a COMMUNITY server they always run. **Their data is kept**: only `ov stack destroy --delete-data` deletes it.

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

- On a **COMMUNITY** server, in `config/` on the server. To add an agent of your own, add its file there.
- On a **local** stack, in `config/` of the stack's directory.
- On **PRO**, in the stack: edit it with `ov stack config file edit agent-<name>.yaml`.

## Troubleshooting

On any problem, check these sections:

- [Config Troubleshooting](../configuration/changing-config.md#troubleshooting-configuration)
- [Status and health checks](../operations.md#status)
