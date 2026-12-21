---
title: "Administer Single Node on DigitalOcean with the CLI"
description: "Operate an OpenVidu Single Node DigitalOcean stack with the CLI: change a parameter, run it from another machine, and destroy it."
---

# OpenVidu Single Node administration: DigitalOcean

<div class="provider-chip" markdown>

:material-digital-ocean:{ .provider-chip-icon } DigitalOcean

</div>

--8<-- "self-hosting-cli/common/cli-chip.md"

This page covers what is particular to a stack on DigitalOcean. Run these commands from the stack's directory (`cd my-stack`). For status, logs, modules and everything else, see [Operate a stack](../../operations.md).

## Change a parameter of the stack

Deploy again from the stack's directory with the parameter that changes. This moves the stack to a bigger Droplet:

```bash
ov stack deploy my-stack --cloud digitalocean --param instanceType=s-8vcpu-16gb --mode auto
```

Before asking, `ov` shows what will change. With a new size, the Droplet is off for a few minutes. It cannot move to a size with a smaller disk.

!!! warning

    If the plan says `REPLACES the Droplet`, that machine is created again, **loses its disk** and gets a new public IP, so you must update its DNS record. It happens when you change what it boots with: `--param domainName`, `--param certificateType`, or a newer version of `ov`. Answer `n` to cancel.

OpenVidu's own settings, such as the domain, the certificate and the license, change in the running stack without touching the machine: see [Changing configuration](../../configuration/changing-config.md).

## Operate from another machine

--8<-- "self-hosting-cli/digitalocean/ov-remote.md"

## Destroy the stack

--8<-- "self-hosting-cli/digitalocean/ov-destroy.md"

## Backup and restore

Review the [Backup and restore OpenVidu deployments](../../how-to-guides/backup-and-restore.md) guide for recommended backup workflows.
