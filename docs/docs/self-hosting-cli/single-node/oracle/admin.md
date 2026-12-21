---
title: "Administer Single Node on Oracle Cloud with the CLI"
description: "Operate an OpenVidu Single Node stack on Oracle Cloud with the OpenVidu CLI: change a parameter, run it from another machine and destroy it."
---

# OpenVidu Single Node administration: Oracle Cloud Infrastructure

--8<-- "self-hosting-cli/oracle/provider-chip.md"

--8<-- "self-hosting-cli/common/cli-chip.md"

This page covers what is particular to a stack on Oracle Cloud. Run these commands from the stack's directory (`cd my-stack`). For status, logs, modules and everything else, see [Operate a stack](../../operations.md).

## Change a parameter of the stack { #change-a-parameter-of-the-stack }

Deploy again from the stack's directory with the parameter that changes. This sets the machine to 4 OCPUs and 16 GB of memory:

```bash
ov stack deploy my-stack --cloud oracle --param instanceType=VM.Standard.E4.Flex \
  --param instanceOCPUs=4 --param instanceMemory=16 --mode auto
```

Before asking, `ov` shows what will change. With a new size, the machine restarts.

!!! warning

    If the plan says `REPLACES the instance`, that machine is created again, **loses its disk** and gets a new public IP, so you must update its DNS record. It happens when you change what it boots with: `--param domainName`, `--param certificateType`, or a newer version of `ov`. Answer `n` to cancel.

OpenVidu's own settings, such as the domain, the certificate and the license, change in the running stack without touching the machine: see [Changing configuration](../../configuration/changing-config.md).

## Operate from another machine { #operate-from-another-machine }

--8<-- "self-hosting-cli/oracle/ov-remote.md"

## Destroy the stack { #destroy-the-stack }

--8<-- "self-hosting-cli/oracle/ov-destroy.md"

## Backup and restore { #backup-and-restore }

--8<-- "self-hosting-cli/oracle/backup-and-restore.md"
