---
title: "Administer OpenVidu Single Node on AWS with the CLI"
description: "Administer an OpenVidu Single Node AWS stack with the OpenVidu CLI: change parameters, operate it remotely and destroy it."
---

# OpenVidu Single Node administration: AWS

<div class="provider-chip" markdown>

:material-aws:{ .provider-chip-icon } AWS

</div>

--8<-- "self-hosting-cli/common/cli-chip.md"

This page covers what is particular to a stack on AWS. Run these commands from the stack's directory (`cd my-stack`). For status, logs, modules and everything else, see [Operate a stack](../../operations.md).

## Change a parameter of the stack

Deploy again with the parameter that changes. This one changes the size of the machine:

```bash
ov stack deploy my-stack --cloud aws --param InstanceType=c6a.2xlarge --mode auto
```

`ov` shows what changes and asks before applying it. The machine is off for a few minutes while it changes.

OpenVidu's own settings, such as the domain, the certificate and the license, change in the running stack without touching the machine: see [Changing configuration](../../configuration/changing-config.md).

## Operate from another machine { #operate-from-another-machine }

--8<-- "self-hosting-cli/aws/ov-remote.md"

## Destroy the stack

--8<-- "self-hosting-cli/aws/ov-destroy.md"

## Backup and restore

Review the [Backup and restore OpenVidu deployments](../../how-to-guides/backup-and-restore.md) guide for recommended backup workflows.
