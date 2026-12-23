---
title: "Upgrade OpenVidu with the OpenVidu CLI"
description: "Update any OpenVidu stack with the OpenVidu CLI, keeping its configuration and data, and convert a deployment installed with install.sh into a stack."
---

# Upgrade OpenVidu

--8<-- "self-hosting-cli/common/cli-chip.md"

Each version of `ov` deploys the same version of OpenVidu. To upgrade, [install the `ov` of the version you want](install-cli.md#install-the-openvidu-cli) and run `ov stack update` with it. It is the same on every deployment.

| You have | Follow |
| --- | --- |
| A stack deployed with `ov` | [Update a stack](#update-a-stack) |
| A local stack deployed with `ov` | Run `ov stack deploy` from its directory with the new `ov` |
| A deployment installed with `install.sh` on your own servers | [Convert a deployment installed with install.sh](#migrate-a-deployment-installed-by-installsh) |
| A deployment created from OpenVidu's cloud templates | [It cannot be converted yet](#a-deployment-from-the-cloud-templates) |

## Update a stack { #update-a-stack }

The machines do not change, and your data and configuration are kept. OpenVidu stops for a short while, so do it when nobody is using it.

**1. Make a copy**, in case you need to go back later. See [Backup and restore](how-to-guides/backup-and-restore.md).

**2. Install the `ov` of the new version.** Its installer replaces the one you have:

```bash
curl -fsSL https://get.openvidu.io/cli/<new-version>/install.sh | sh
ov version
```

**3. See what will change**, from the stack's directory. This does not touch anything:

```console
$ cd my-stack
$ ov stack update --dry-run
update stack "my-stack" on 10.0.0.3 from OpenVidu <old-version> to <new-version>
configuration: 2 file(s) take <new-version>'s version, 0 keep your edits, 0 new, 0 removed, 18 unchanged
…
(dry run — nothing changed; the stack still runs <old-version>)
```

If a file says `in conflict`, you and the new version changed the same lines. Keep a copy of your change, undo it, update, and make it again.

**4. Update.** It shows the same plan and asks before starting:

```bash
ov stack update
```

**5. Check it.** Make a test call too:

```bash
ov stack test
```

### If the update fails { #if-the-update-fails }

`ov` **goes back to the previous version** by itself: when a step fails, and also when the new version does not answer in time. It says so at the end, and your stack keeps working as before:

```console
ov: the update from <old-version> to <new-version> failed and was rolled back: the node runs <old-version> again, unchanged
```

The reason is in the line that starts with `✗`, a little above. Solve it and run `ov stack update` again.

### Differences between editions { #update-editions }

=== "OpenVidu **COMMUNITY**{ .openvidu-tag .openvidu-community-tag }"

    - **Your changes to the files are kept.** If you and the new version changed the same value, the update stops before touching anything and tells you which one.
    - **The only downtime is the restart.**
    - If you press Ctrl-C it also goes back. Let it finish: a second Ctrl-C leaves it halfway.

=== "OpenVidu **PRO**{ .openvidu-tag .openvidu-pro-tag }"

    - **Your configuration is kept.** If you and the new version changed the same value, the update stops before touching anything and tells you which one.
    - **The plan** shows the services that restart and the values that change.
    - If going back to the previous version does not finish, run `ov stack update --rollback`.

    If the update ends with a note about the `ov` of the node, replace `/usr/local/bin/ov` there with the new one. It happens on cloud stacks and on those deployed with `--this-node`.

## Convert a deployment installed with install.sh { #migrate-a-deployment-installed-by-installsh }

`ov stack update` converts, **once**, a deployment installed on your own servers with `install.sh` into a stack of the OpenVidu CLI. It uses the same machines and keeps your configuration, modules, certificates, recordings, and the rooms and users of OpenVidu Meet.

!!! warning "Back up first"

    If the conversion fails near the end, you must undo it by hand. [Back up the deployment](../self-hosting/how-to-guides/backup-and-restore.md) before you start.

!!! info "The deployment must run OpenVidu 3.10"

    If it runs an older version, upgrade it first with [its own updater](../self-hosting/single-node/upgrade.md).

As with `ov stack deploy`, the name creates the stack's directory: `ov stack update web …` records the stack in `./web`, and you operate it from there. `--dry-run` only shows the plan:

=== "Single Node"

    ```bash
    ov stack update web --ssh ubuntu@<host> --ssh-key ~/.ssh/key --dry-run   # the plan
    ov stack update web --ssh ubuntu@<host> --ssh-key ~/.ssh/key             # asks, then converts it
    ```

    Or, on the node itself, `sudo ov stack update web --this-node`.

    A COMMUNITY node keeps running on Docker Compose. A PRO node moves to Kubernetes, on the same machine.

=== "Elastic"

    `--ssh` is the master node and `--media-node` each media node. Name all of them:

    ```bash
    ov stack update el --ssh ubuntu@10.0.0.5 --ssh-key ~/.ssh/key --media-node 10.0.0.7 --dry-run
    ov stack update el --ssh ubuntu@10.0.0.5 --ssh-key ~/.ssh/key --media-node 10.0.0.7
    ```

    The data stays in place. Logs and metrics start from zero.

=== "High Availability"

    `--ssh` is one master node, `--master-node` each of the other three and `--media-node` each media node:

    ```bash
    ov stack update ha --ssh ubuntu@10.0.0.5 --ssh-key ~/.ssh/key \
      --master-node 10.0.0.6 --master-node 10.0.0.7 --master-node 10.0.0.8 \
      --media-node 10.0.0.9 --dry-run
    ```

    The data is copied while the old deployment keeps running. **What users write in the last seconds before it stops is lost.** Logs, metrics and Grafana's own data start from zero.

The SSH user, key and port are the same for every node.

### If the conversion fails

If you edited the same lines `ov` changes, it stops before touching anything. After that, `ov` goes back to the installed version by itself only up to a point:

| Deployment | Rolls back to the installed version |
| --- | --- |
| Single Node **COMMUNITY**{ .openvidu-tag .openvidu-community-tag } | Always, on a failure or on Ctrl-C |
| Single Node **PRO**{ .openvidu-tag .openvidu-pro-tag } and Elastic | Until OpenVidu is installed on Kubernetes |
| High Availability | Until the data is loaded and the rest of the new stack starts |

After that point the old deployment stays stopped, and `ov` prints the commands to put it back, or to remove it once the new one works.

## A deployment created from the cloud templates { #a-deployment-from-the-cloud-templates }

**They cannot be moved to the OpenVidu CLI yet.** Keep operating them with the guides of the [deployment with scripts](../self-hosting/index.md#choose-how-to-deploy).

`ov stack update` refuses them and changes nothing. If you ran `install.sh` by hand on a cloud machine, `--skip-cloud-check` converts it, with no guarantee.

## Next steps

- [Operate the stack](operations.md): status, logs, start and stop.
- [Change the configuration](configuration/changing-config.md) or [the modules](how-to-guides/enable-disable-modules.md).
