---
title: "Administer OpenVidu HA on Azure with the CLI"
description: "Administer an OpenVidu High Availability stack on Azure with the CLI: change a parameter, scale the media nodes, operate it remotely, and destroy it."
---

# OpenVidu High Availability administration: Azure

<div class="provider-chip" markdown>

:material-microsoft-azure:{ .provider-chip-icon } Azure

</div>

--8<-- "self-hosting-cli/common/cli-chip.md"

This page covers what is particular to a stack on Azure. Run these commands from the stack's directory (`cd my-stack`). For status, logs, modules and everything else, see [Operate a stack](../../operations.md).

## Change a parameter of the stack

Deploy again with the parameter that changes, for example the size of the media nodes:

```bash
ov stack deploy my-stack --cloud azure --param mediaNodeInstanceType=Standard_F16s_v2 --mode auto
```

`ov` shows what changes and asks before applying it.

OpenVidu's own settings, such as the certificate and the license, change in the running stack without touching the machines: see [Changing configuration](../../configuration/changing-config.md).

!!! warning "Not verified on Azure yet"

    Redeploys have not been tested on Azure yet. Before one in production, review the changes with `--mode assisted`.

## Scale the media nodes { #scale-the-media-nodes }

The media nodes **autoscale** by default. These parameters, set when you deploy, control how many there are:

- `minNumberOfMediaNodes`, `maxNumberOfMediaNodes`: the autoscaling range.
- `fixedNumberOfMediaNodes`: exactly that many media nodes, with no autoscaling.

!!! warning "Changing the count on an existing Azure stack is not verified yet"

    It has not been tested yet. Azure refuses the change while more media nodes are running than the new limits allow.

**No live session is cut**: a media node that leaves takes no new rooms, and is removed once its rooms, recordings and ingests have ended. See [Autoscaling](../../operations.md#autoscaling) for how it works.

## Operate from another machine

--8<-- "self-hosting-cli/azure/ov-remote.md"

## Destroy the stack

--8<-- "self-hosting-cli/azure/ov-destroy.md"

## Backup and restore

Review the [Backup and restore OpenVidu deployments](../../how-to-guides/backup-and-restore.md) guide for recommended backup workflows.
