---
title: "Administer OpenVidu Elastic on-premises with the CLI"
description: "Administer OpenVidu Elastic on your own servers with the OpenVidu CLI: add and drain media nodes, operate the stack, and back up its data."
---

# OpenVidu Elastic administration: On-premises

<div class="provider-chip" markdown>

:material-server:{ .provider-chip-icon } On-premises

</div>

--8<-- "self-hosting-cli/common/cli-chip.md"

This page covers what is specific to OpenVidu Elastic on your own servers: adding and removing Media Nodes, destroying the stack and backing it up. For status, logs, start and stop, configuration and modules, see [Operate a stack](../../operations.md).

## Add a media node { #add-a-media-node }

This joins one more server to the stack as a Media Node. Run it from the stack's directory:

```console
$ ov stack join --ssh ubuntu@10.0.0.9 --as media
→ reading the join address and token from 10.0.0.3
→ checking the ports of 10.0.0.9 from here and from the stack's masters
…
▶ Join the cluster…
   · upload the OpenVidu node-agent installer
   · join 10.0.0.9 to the stack as a media node
   ✓ Join the cluster
…
✔ 10.0.0.9 joined the stack as a media node.
```

If a required port is closed, it stops before installing anything. **Make sure `8472/udp` is open between the nodes**: the check cannot verify it on a running stack, and without it the media server of the new node keeps restarting.

Other ways to do it:

- **From the machine itself**, without SSH from your directory:

    ```bash
    ssh <master> sudo ov stack join-info | ssh <media-node> sudo ov stack join --this-node --as media --join-info -
    ```

- **Reviewing the commands first**: add `--mode assisted`. `ov` guarantees it only when you run its commands as it prints them.

## Take a media node out { #take-a-node-out }

Log into the Media Node and run this. It stops sending new rooms to the node, waits for the ones it holds and takes the node out:

```console
$ sudo ov stack leave --this-node --drain --uninstall
⏳ draining <node>: no new rooms come here; waiting, with no time limit, for the ones it holds
…
✔ <node> has no sessions left.
✔ this machine left the stack.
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
