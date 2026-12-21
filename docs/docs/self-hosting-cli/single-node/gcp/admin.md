---
title: "Administer Single Node on Google Cloud with the CLI"
description: "Administer OpenVidu Single Node on Google Cloud from the directory that deployed it: change a parameter, operate it remotely and destroy it."
---

# OpenVidu Single Node administration: Google Cloud Platform

<div class="provider-chip" markdown>

:material-google-cloud:{ .provider-chip-icon } Google Cloud Platform

</div>

--8<-- "self-hosting-cli/common/cli-chip.md"

This page covers what is particular to a stack on Google Cloud. Run these commands from the stack's directory (`cd my-stack`). For status, logs, modules and everything else, see [Operate a stack](../../operations.md).

## Change a parameter of the stack { #change-a-parameter-of-the-stack }

Deploy again with the parameter that changes, for example the size of the machine:

```bash
ov stack deploy my-stack --cloud gcp --param instanceType=e2-standard-8 --mode auto
```

Before asking, `ov` shows what will change. With a new size, the machine is off for a few minutes.

!!! warning

    If the plan says `REPLACES the machine`, that machine is created again, **loses its disk** and is down until it installs again. It happens when you change what it boots with: `--param domainName`, `--param certificateType`, or a newer version of `ov`. Answer `n` to cancel.

OpenVidu's own settings, such as the domain, the certificate and the license, change in the running stack without touching the machine: see [Changing configuration](../../configuration/changing-config.md).

## Operate from another machine { #operate-from-another-machine }

--8<-- "self-hosting-cli/gcp/ov-remote.md"

## Destroy the stack { #destroy-the-stack }

--8<-- "self-hosting-cli/gcp/ov-destroy.md"

## Backup and restore { #backup-and-restore }

Review the [Backup and restore OpenVidu deployments](../../how-to-guides/backup-and-restore.md) guide for recommended backup workflows.
