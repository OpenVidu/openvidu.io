---
title: "Administer OpenVidu HA on Google Cloud with the CLI"
description: "Administer OpenVidu High Availability on Google Cloud from its directory: change a parameter, scale the media nodes, operate it remotely and destroy it."
---

# OpenVidu High Availability administration: Google Cloud Platform

<div class="provider-chip" markdown>

:material-google-cloud:{ .provider-chip-icon } Google Cloud Platform

</div>

--8<-- "self-hosting-cli/common/cli-chip.md"

This page covers what is particular to a stack on Google Cloud. Run these commands from the stack's directory (`cd my-stack`). For status, logs, modules and everything else, see [Operate a stack](../../operations.md).

## Change a parameter of the stack { #change-a-parameter-of-the-stack }

Deploy again with the parameter that changes, for example the size of the master nodes:

```bash
ov stack deploy my-stack --cloud gcp --param masterNodeInstanceType=e2-standard-8 --mode auto
```

Before asking, `ov` shows what will change.

!!! warning

    If the plan says `REPLACES the machine`, that machine is created again, **loses its disk** and is down until it installs again. It happens when you change what it boots with: `--param domainName`, `--param certificateType`, or a newer version of `ov`. Answer `n` to cancel.

OpenVidu's own settings, such as the certificate and the license, change in the running stack without touching the machines: see [Changing configuration](../../configuration/changing-config.md).

## Scale the media nodes { #scale-the-media-nodes }

The media nodes **autoscale** by default. These parameters control how many there are:

| Parameter | Meaning |
| --- | --- |
| `minNumberOfMediaNodes`, `maxNumberOfMediaNodes` | the autoscaling range |
| `fixedNumberOfMediaNodes` | `0` (the default) autoscales; a value greater than `0` runs exactly that many media nodes, with no autoscaler |

For example, to change the maximum:

```bash
ov stack deploy my-stack --cloud gcp --param maxNumberOfMediaNodes=3 --mode auto
```

**No live session is cut**: a media node that leaves takes no new rooms, and is removed once its rooms, recordings and ingests have ended. See [Autoscaling](../../operations.md#autoscaling) for how it works.

The command returns before the new media nodes have joined. `ov stack status --wait` waits for them.

## Operate from another machine { #operate-from-another-machine }

--8<-- "self-hosting-cli/gcp/ov-remote.md"

## Destroy the stack { #destroy-the-stack }

--8<-- "self-hosting-cli/gcp/ov-destroy.md"

## Backup and restore { #backup-and-restore }

Review the [Backup and restore OpenVidu deployments](../../how-to-guides/backup-and-restore.md) guide for recommended backup workflows.
