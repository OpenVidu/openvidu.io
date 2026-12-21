---
title: "Administer OpenVidu Single Node on Azure with the CLI"
description: "Administer an OpenVidu Single Node stack on Azure with the CLI: change a template parameter, operate it from another machine, and destroy it."
---

# OpenVidu Single Node administration: Azure

<div class="provider-chip" markdown>

:material-microsoft-azure:{ .provider-chip-icon } Azure

</div>

--8<-- "self-hosting-cli/common/cli-chip.md"

This page covers what is particular to a stack on Azure. Run these commands from the stack's directory (`cd my-stack`). For status, logs, modules and everything else, see [Operate a stack](../../operations.md).

## Change a parameter of the stack

Deploy again with the parameter that changes, for example the size of the machine:

```bash
ov stack deploy my-stack --cloud azure --param instanceType=Standard_D8s_v3 --mode auto
```

`ov` shows what changes and asks before applying it.

OpenVidu's own settings, such as the domain, the certificate and the license, change in the running stack without touching the machine: see [Changing configuration](../../configuration/changing-config.md).

## Operate from another machine

--8<-- "self-hosting-cli/azure/ov-remote.md"

## Destroy the stack

--8<-- "self-hosting-cli/azure/ov-destroy.md"

## Backup and restore

Review the [Backup and restore OpenVidu deployments](../../how-to-guides/backup-and-restore.md) guide for recommended backup workflows.
