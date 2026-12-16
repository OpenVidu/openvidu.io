---
title: "Administer OpenVidu HA on DigitalOcean with the CLI"
description: "Operate an OpenVidu High Availability DigitalOcean stack with the CLI: scale the media nodes, change a parameter, and destroy it."
---

# OpenVidu High Availability administration: DigitalOcean

<div class="provider-chip" markdown>

:material-digital-ocean:{ .provider-chip-icon } DigitalOcean

</div>

--8<-- "self-hosting-cli/common/cli-chip.md"

This page covers what is specific to this deployment. For status, logs, start and stop, configuration and modules, see [Operate a stack](../../operations.md).

## Change a parameter of the stack

Deploy again from the stack's directory with the parameter that changes, for example the size of the machines:

```bash
ov stack deploy openvidu --cloud digitalocean --param masterNodesInstanceType=s-8vcpu-16gb --mode auto -y
```

Before asking, `ov` shows what will change. A Droplet that changes size is off for a few minutes, and cannot move to a size with a smaller disk. Media nodes that are already running keep their size until they are replaced.

!!! warning "Do not rotate the API token with a redeploy"

    Changing `$DIGITALOCEAN_TOKEN` in a redeploy replaces the first master node.

OpenVidu's own settings, such as the certificate and the license, change in the running stack without touching the machines: see [Changing configuration](../../configuration/changing-config.md).

## Scale the media nodes { #scale-the-media-nodes }

The media nodes **autoscale** by default. These parameters control how many there are:

- `minNumberOfMediaNodes`, `maxNumberOfMediaNodes`: the range the autoscaler keeps.
- `fixedNumberOfMediaNodes`: exactly that many media nodes, with no autoscaling. `0` goes back to autoscaling.

For example, to allow up to three:

```bash
ov stack deploy openvidu --cloud digitalocean --param maxNumberOfMediaNodes=3 --mode auto -y
```

Or run exactly one media node:

```bash
ov stack deploy openvidu --cloud digitalocean --param fixedNumberOfMediaNodes=1 --mode auto -y
```

**No live session is cut**: a media node that leaves takes no new rooms, and is removed once its rooms, recordings and ingests have ended. The deploy waits up to two hours for it; `$OPENVIDU_MEDIA_DRAIN_TIMEOUT` (seconds) changes that limit, after which the node is removed anyway. See [Autoscaling](../../operations.md#autoscaling) for how it works.

The command returns before the new media nodes have joined. `ov stack status --wait` waits for them.

## Operate from another machine

--8<-- "self-hosting-cli/digitalocean/ov-remote.md"

## Destroy the stack

--8<-- "self-hosting-cli/digitalocean/ov-destroy.md"

## Backup and restore

Review the [Backup and restore OpenVidu deployments](../../how-to-guides/backup-and-restore.md) guide for recommended backup workflows.
