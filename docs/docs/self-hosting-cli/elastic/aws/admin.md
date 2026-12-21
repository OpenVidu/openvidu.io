---
title: "Administer OpenVidu Elastic on AWS with the CLI"
description: "Administer an OpenVidu Elastic AWS stack with the OpenVidu CLI: scale the media nodes, change parameters, operate it remotely and destroy it."
---

# OpenVidu Elastic administration: AWS

<div class="provider-chip" markdown>

:material-aws:{ .provider-chip-icon } AWS

</div>

--8<-- "self-hosting-cli/common/cli-chip.md"

This page covers what is particular to a stack on AWS. Run these commands from the stack's directory (`cd my-stack`). For status, logs, modules and everything else, see [Operate a stack](../../operations.md).

## Change a parameter of the stack

Deploy again with the parameters that change. This one changes the sizes of the machines:

```bash
ov stack deploy my-stack --cloud aws \
  --param MasterNodeInstanceType=c6a.2xlarge --param MediaNodeInstanceType=c6a.4xlarge --mode auto
```

`ov` shows what changes and asks before applying it.

OpenVidu's own settings, such as the domain, the certificate and the license, change in the running stack without touching the machines: see [Changing configuration](../../configuration/changing-config.md).

## Scale the media nodes { #scale-the-media-nodes }

The media nodes **autoscale** by default. These parameters control how many there are:

| Parameter | Meaning |
| --- | --- |
| `MinNumberOfMediaNodes`, `MaxNumberOfMediaNodes` | The autoscaling range |
| `FixedNumberOfMediaNodes` | A fixed number of media nodes (`0` = autoscaling, the default) |

This allows up to three:

```bash
ov stack deploy my-stack --cloud aws --param MaxNumberOfMediaNodes=3 --mode auto
```

**No live session is cut**: a media node that leaves takes no new rooms, and is removed once its rooms, recordings and ingests have ended. See [Autoscaling](../../operations.md#autoscaling) for how it works.

The command returns before the new media nodes have joined. `ov stack status --wait` waits for them.

## Operate from another machine { #operate-from-another-machine }

--8<-- "self-hosting-cli/aws/ov-remote.md"

## Destroy the stack

--8<-- "self-hosting-cli/aws/ov-destroy.md"

## Backup and restore

Review the [Backup and restore OpenVidu deployments](../../how-to-guides/backup-and-restore.md) guide for recommended backup workflows.
