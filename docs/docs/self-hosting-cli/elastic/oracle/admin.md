---
title: "Administer OpenVidu Elastic on Oracle Cloud with the CLI"
description: "Operate an OpenVidu Elastic stack on Oracle Cloud with the OpenVidu CLI: scale the media nodes, change a parameter and destroy the stack."
---

# OpenVidu Elastic administration: Oracle Cloud Infrastructure

--8<-- "self-hosting-cli/oracle/provider-chip.md"

--8<-- "self-hosting-cli/common/cli-chip.md"

This page covers what is particular to a stack on Oracle Cloud. Run these commands from the stack's directory (`cd my-stack`). For status, logs, modules and everything else, see [Operate a stack](../../operations.md).

## Change a parameter of the stack { #change-a-parameter-of-the-stack }

Deploy again from the stack's directory with the parameter that changes. Before asking, `ov` shows what will change: a machine that changes size restarts.

!!! warning

    If the plan says `REPLACES the master`, that machine is created again, **loses its disk** and gets a new public IP. It happens when you change what it boots with: `--param domainName`, `--param certificateType`, or a newer version of `ov`. Answer `n` to cancel.

OpenVidu's own settings, such as the domain, the certificate and the license, change in the running stack without touching the machines: see [Changing configuration](../../configuration/changing-config.md).

## Scale the media nodes { #scale-the-media-nodes }

The media nodes **autoscale** by default, between `minNumberOfMediaNodes` and `maxNumberOfMediaNodes`. See [Autoscaling](../../operations.md#autoscaling) for how it works.

This runs exactly two media nodes, with no autoscaling and no scale-in function:

```bash
ov stack deploy my-stack --cloud oracle --param fixedNumberOfMediaNodes=2 --mode auto
```

This goes back to autoscaling, with up to six media nodes (outside `eu-madrid-1` it also needs `--param scale_in_function_image=<image>`: see the [requirements](install.md#requirements)):

```bash
ov stack deploy my-stack --cloud oracle --param fixedNumberOfMediaNodes=0 \
  --param maxNumberOfMediaNodes=6 --mode auto
```

!!! info "The media nodes that go drain first"

    A media node that leaves takes no new rooms, and is removed once its rooms, recordings and ingests have ended. The deploy waits up to two hours for it; `$OPENVIDU_MEDIA_DRAIN_TIMEOUT` (seconds) changes that limit. You need `oci` and `jq` on your machine.

The command returns before the new media nodes have joined. `ov stack status --wait` waits for them.

## Operate from another machine { #operate-from-another-machine }

--8<-- "self-hosting-cli/oracle/ov-remote.md"

## Destroy the stack { #destroy-the-stack }

--8<-- "self-hosting-cli/oracle/ov-destroy.md"

## Backup and restore { #backup-and-restore }

--8<-- "self-hosting-cli/oracle/backup-and-restore.md"
