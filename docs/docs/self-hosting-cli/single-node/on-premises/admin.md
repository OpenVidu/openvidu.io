---
title: "Administer OpenVidu Single Node on-premises with the CLI"
description: "Administer OpenVidu Single Node on your own servers with the OpenVidu CLI: status, logs, the health check, start and stop, and backup."
---

# OpenVidu Single Node administration: On-premises

<div class="provider-chip" markdown>

:material-server:{ .provider-chip-icon } On-premises

</div>

--8<-- "self-hosting-cli/common/cli-chip.md"

This page covers what is specific to a Single Node on your own server: operating it from another machine, destroying it and backing it up. For status, logs, start and stop, configuration and modules, see [Operate a stack](../../operations.md).

## Operate from another machine { #operate-from-another-machine }

To operate the stack from another machine, or if you lost its directory, import it. This creates `./my-stack` from the stack running on the server:

```bash
ov stack import my-stack --ssh ubuntu@<server> --ssh-key ~/.ssh/id_ed25519
cd my-stack
```

On the server itself, use `sudo ov stack import --this-node`. How several people share a stack depends on the edition:

=== "OpenVidu **COMMUNITY**{ .openvidu-tag .openvidu-community-tag }"

    The configuration is in the files of the server, and each directory has a **copy**. It suits one administrator, or a small team that coordinates. If your copy is old, refresh it from the stack's directory with `ov stack import --ssh … --replace`.

=== "OpenVidu **PRO**{ .openvidu-tag .openvidu-pro-tag }"

    The configuration is in the stack itself, so every administrator always sees the same one. It suits a **team**. Without SSH access, import a file written with `ov stack export --bundle --out <file>`: `ov stack import my-stack -f <file>`.

For a stack on a cloud, see the guide of that cloud, for example [AWS](../aws/admin.md#operate-from-another-machine).

## Destroy { #destroy }

Run it from the stack's directory, and choose what happens to the data:

- **`--keep-data`** keeps the data, the configuration and the credentials on the server. The same `ov stack deploy` brings the stack back.
- **`--delete-data`** deletes everything, and **cannot be undone**. [Back up](#backup-and-restore) first.

This removes the stack and keeps its data on the server:

```bash
ov stack destroy --keep-data
```

It asks you to type the name of the stack. `--dry-run` only shows what it would do. Docker, Kubernetes and `ov` stay installed.

=== "OpenVidu **COMMUNITY**{ .openvidu-tag .openvidu-community-tag }"

    The data is in `/opt/openvidu`.

=== "OpenVidu **PRO**{ .openvidu-tag .openvidu-pro-tag }"

    The data is in the volumes of the cluster. An external MongoDB or S3 is never touched.

    If the stack was converted from `install.sh`, `--delete-data` does not delete `/opt/openvidu/data`.

To delete what `--keep-data` left, deploy the stack again and destroy it with `--delete-data`.

## Backup and restore { #backup-and-restore }

See [Backup and restore](../../how-to-guides/backup-and-restore.md). On PRO, use [Method 3](../../how-to-guides/backup-and-restore.md#method-3-only-backup-data-from-minios3-and-mongodb) or, with external services, [Method 4](../../how-to-guides/backup-and-restore.md#method-4-only-snapshots-provided-by-external-services-used-for-s3-or-mongodb).
