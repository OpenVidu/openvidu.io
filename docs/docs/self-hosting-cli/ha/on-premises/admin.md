---
title: "Administer OpenVidu HA on-premises with the CLI"
description: "Administer OpenVidu High Availability on your own servers with the OpenVidu CLI: join and drain nodes, operate the stack, and back up its data."
---

# OpenVidu High Availability administration: On-premises

<div class="provider-chip" markdown>

:material-server:{ .provider-chip-icon } On-premises

</div>

--8<-- "self-hosting-cli/common/cli-chip.md"

This page covers what is specific to OpenVidu High Availability on your own servers: adding and removing nodes, destroying the stack and backing it up. For status, logs, start and stop, configuration and modules, see [Operate a stack](../../operations.md).

## Add a media node { #add-a-media-node }

This joins one more server to the stack as a Media Node. Run it from the stack's directory:

```bash
ov stack join --ssh ubuntu@<media-node> --as media
```

If a required port is closed, it stops before installing anything. **Make sure `8472/udp` is open between the nodes**: the check cannot verify it on a running stack, and without it the media server of the new node keeps restarting.

You can also [run it on the machine itself or review the commands first](../../elastic/on-premises/admin.md#add-a-media-node).

## Add a master node { #add-a-master-node }

There are always four masters, and the deploy joins them. Use this only if one is missing, for example after a deploy that stopped halfway. This joins a server as a master, from the stack's directory:

```bash
ov stack join --ssh ubuntu@<master> --as master --lb-host <load-balancer> --public-ip <master's public IP>
```

See [Expose the masters](install.md#expose-the-masters).

## Take a media node out { #take-a-node-out }

Log into the Media Node and run this. It stops sending new rooms to the node, waits for the ones it holds and takes the node out:

```bash
sudo ov stack leave --this-node --drain --uninstall
```

`--uninstall` also removes what `ov` installed. The server can join again later. Master nodes cannot leave.

If the command says that some recordings were not uploaded, copy them from `/var/lib/openvidu/egress/backup_storage` before you delete the machine.

## Graceful drain { #graceful-drain }

With `--drain`, the node takes no new rooms, and the command waits **with no time limit** until its rooms, recordings and ingests have ended. If you interrupt it, the node keeps draining: run it again to keep waiting.

## Destroy { #destroy }

It works as on a [Single Node](../../single-node/on-premises/admin.md#destroy). With `--keep-data` the media nodes stay joined, so the same `ov stack deploy` brings the stack back. This removes the stack and keeps its data:

```bash
ov stack destroy --keep-data
```

`--delete-data` deletes everything and **cannot be undone**: back up first. To remove what `ov` installed on a media node, run `sudo ov stack leave --this-node --uninstall` on it.

## Backup and restore { #backup-and-restore }

Review the [Backup and restore OpenVidu deployments](../../how-to-guides/backup-and-restore.md) guide for recommended backup workflows.
