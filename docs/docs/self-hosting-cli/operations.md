---
title: "Operate an OpenVidu stack with the OpenVidu CLI"
description: "The operations every OpenVidu stack shares with the OpenVidu CLI: status, logs, ports, start and stop, scaling, configuration, modules and scripting."
---

# Operate a stack

--8<-- "self-hosting-cli/common/cli-chip.md"

The commands on this page are the same on every deployment. Run them from [the stack's directory](index.md#the-stack-directory), the one `ov stack deploy` created:

```bash
cd my-stack
```

From anywhere else, add `--dir <path>`. On a server of the stack, use `sudo`. If you have just installed OpenVidu, begin with [First steps](first-steps.md).

**Every day**

| I want to… | Use |
| --- | --- |
| See if everything works | [`ov stack status`](#status) and [`ov stack test`](#health-test) |
| Know what a service is doing | [`ov stack logs`](#logs) |
| Restart a service | [`ov stack restart`](#start-stop-and-restart) |
| Change the configuration | [`ov stack config`](configuration/changing-config.md) |
| Turn a feature on or off | [`ov stack module`](#modules-and-agents) |

**From time to time**

| I want to… | Use |
| --- | --- |
| Install a new version | [`ov stack update`](upgrade.md) |
| Back up the data, or restore it | [Backup and restore](how-to-guides/backup-and-restore.md) |
| Renew the certificate or the license | [Its guide](how-to-guides/renew-certificate-and-license.md) |
| Get a message when something fails | [Monitor your stack](how-to-guides/monitor-and-alerts.md) |
| Support more users | [Scale the media nodes](#autoscaling), or a bigger machine: `ov stack deploy <name> --cloud <cloud> --param …`, in the administration guide of your cloud |
| Turn the machines off for some days | [Power off the machines](#power-off-the-machines) |
| Use the stack from another computer | [`ov stack import`](single-node/on-premises/admin.md#operate-from-another-machine) |
| Remove everything | [`ov stack destroy`](single-node/on-premises/admin.md#destroy) |

**When something fails**, go to [Something does not work](troubleshooting.md).

## Status { #status }

`ov stack status` shows the services and the nodes:

```console
$ ov stack status
SERVICE             NODES      READY   STATE
ov-livekit-server   10.5.0.3   1/1     running
ov-egress           10.5.0.3   1/1     running
…

HOST       ROLE     STATE    DATA DISK USED
10.5.0.3   single   active   33% (588.6 GiB free)
```

If every service says `running`, with all its instances ready (`1/1`), they are fine. See [what each state means](troubleshooting.md#find-the-problem). It warns when a disk is 85% used, and `-v` shows more detail. `--wait` blocks until the stack is ready:

```bash
ov stack status --wait
```

It waits 5 minutes by default. After a first PRO deploy, raise it with `--wait-timeout 15m`.

## Describe { #describe }

`ov stack describe` shows the addresses of the stack, a summary of its configuration and its services.

## Health test { #health-test }

`ov stack test` checks that the stack answers and that every service is ready:

```console
$ ov stack test
✓ openvidu-active    10.0.0.3   active
✓ 12/12 services ready
all 2 check(s) passed
```

If something fails it names the service, and exits with `8`, so you can use it in a script. It does not check the certificate, the domain or the ports from outside: for that, see [The web page does not open](troubleshooting.md#the-web-page-does-not-open).

## Logs { #logs }

This follows the logs of one service, by the name `ov stack status` shows (`meet`, `livekit-server`…):

```bash
ov stack logs <service> -f
```

Without a service, `ov stack logs -f` follows every service. Without `-f` it prints the logs and returns: `--tail 50` keeps the last 50 lines and `--since 30m` those of the last 30 minutes.

## Ports { #ports }

`ov stack check-ports` checks that the ports OpenVidu needs reach the server, TCP **and** UDP. Run it before going live: with a blocked media port, the stack looks healthy but has no audio or video.

To check UDP too, the stack must be stopped for a few seconds. This starts it again whatever the result:

```bash
ov stack stop && ov stack check-ports; ov stack start
```

On a PRO stack on Google Cloud, Oracle Cloud or DigitalOcean, add `--ssh <user>@<master> --ssh-key <key>` to the check.

It never changes your firewall: it prints the command that fixes it. To check a machine before deploying, use `--ssh [user@]host`.

## Start, stop and restart { #start-stop-and-restart }

You do not need this to change the configuration: [`ov stack config`](configuration/changing-config.md) restarts what it has to. Restart a service when it is not working well, or stop one you do not want running for a while.

**1. Find the name of the service**, in the column `SERVICE`. You can leave out `ov-`, so `ov-meet` is also `meet`:

```bash
ov stack status
```

**2. See what would happen**, without doing it:

```bash
ov stack restart meet --dry-run
```

**3. Restart it.** `ov` waits until the service is ready again:

```console
$ ov stack restart egress
restarting ov-egress: 1 instance, all at once
✓ restart ov-egress@my-server
✓ ov-egress is ready: 1/1 instances, in 5s
```

The same commands stop and start one service, or the whole stack:

| To do this | One service | The whole stack |
| --- | --- | --- |
| Restart | `ov stack restart meet` | `ov stack restart` |
| Stop | `ov stack stop meet` | `ov stack stop` |
| Start | `ov stack start meet` | `ov stack start` |

!!! warning "What stops working meanwhile"

    A service does not answer while it restarts. Restarting `livekit-server`, or the whole stack, cuts the rooms in progress. On PRO, add **`--rolling`** to restart the instances one at a time while the stack serves users.

- A service you stop stays stopped until you start it. On COMMUNITY, restarting the whole stack or changing its configuration starts it too.
- On PRO, restarting the whole stack returns before it is ready. Follow it with `ov stack status --wait`.

## Power off the machines { #power-off-the-machines }

`ov stack stop` leaves the machines running, and costing money on a cloud. To power them off too:

1. Stop the stack from its directory:

    ```bash
    ov stack stop
    ```

2. Power the machines off and, later, on, from your provider's console or on the servers. On Elastic and High Availability, power on the master nodes first. The machines must keep their addresses.

3. Start the stack and wait for it:

    ```bash
    ov stack start
    ov stack status --wait --wait-timeout 15m
    ```

On **COMMUNITY** the services start with the machine. On **PRO** they stay stopped until you run `ov stack start`.

!!! warning "Elastic and High Availability on a cloud"

    Do not follow these steps there: the cloud replaces the media nodes you power off. To spend less, [lower the number of media nodes](#autoscaling).

!!! warning "Destroying a cloud stack is not a way to pause it"

    On a cloud, `ov stack destroy --keep-data` keeps the recordings but deletes the disks of the machines, with MongoDB. [Back up](how-to-guides/backup-and-restore.md) first.

## Configuration { #configuration }

`ov stack config` reads and changes the configuration of the running stack, and restarts only the services it affects. See [How to change OpenVidu configuration](configuration/changing-config.md).

## Modules and agents { #modules-and-agents }

- A **module** is a feature you turn on or off, such as `meet`, `observability` or `ingress`: `ov stack module ls`, `add` and `rm`.
- An **agent** adds AI to the rooms: `ov stack agent ls`, `enable` and `disable`.

A new stack runs `egress`, `dashboard`, `meet` and `observability` on servers and clouds. A local one runs `egress`, `dashboard` and `meet`, plus `v2compatibility` on PRO. Ingress is off. This lists the modules and turns Ingress on:

```bash
ov stack module ls
ov stack module add ingress
```

Modules and agents change while the stack runs. See [Enable and disable modules](how-to-guides/enable-disable-modules.md).

## Scale the media nodes { #autoscaling }

Elastic and High Availability grow and shrink by their media nodes. See [Scalability](../self-hosting/production-ready/scalability.md) for how the load is distributed.

### On a cloud

The media nodes **autoscale by default**. Change the limits from the stack's directory:

```bash
ov stack deploy my-stack --cloud aws --param MaxNumberOfMediaNodes=3 --mode auto
ov stack deploy my-stack --cloud digitalocean --param fixedNumberOfMediaNodes=2 --mode auto
```

| Parameter | Meaning |
| --- | --- |
| `minNumberOfMediaNodes`, `maxNumberOfMediaNodes` | The range of the autoscaling. |
| `initialNumberOfMediaNodes` | The media nodes the first deploy starts with. |
| `scaleTargetCPU` | The average CPU usage, in percent, the autoscaling aims for. |
| `fixedNumberOfMediaNodes` | `0`, the default, autoscales. A greater value runs exactly that many media nodes, and the other parameters are ignored. |

On AWS the names start with a capital letter. **Removing a media node never cuts a live session**: it takes no new rooms and waits for its rooms, recordings and ingests to end.

See the guide of your cloud:

| | Elastic | High Availability |
| --- | --- | --- |
| **AWS** | [Scale the media nodes](elastic/aws/admin.md#scale-the-media-nodes) | [Scale the media nodes](ha/aws/admin.md#scale-the-media-nodes) |
| **Azure** | [Scale the media nodes](elastic/azure/admin.md#scale-the-media-nodes) | [Scale the media nodes](ha/azure/admin.md#scale-the-media-nodes) |
| **Google Cloud** | [Scale the media nodes](elastic/gcp/admin.md#scale-the-media-nodes) | [Scale the media nodes](ha/gcp/admin.md#scale-the-media-nodes) |
| **Oracle Cloud** | [Scale the media nodes](elastic/oracle/admin.md#scale-the-media-nodes) | [Scale the media nodes](ha/oracle/admin.md#scale-the-media-nodes) |
| **DigitalOcean** | [Scale the media nodes](elastic/digitalocean/admin.md#scale-the-media-nodes) | [Scale the media nodes](ha/digitalocean/admin.md#scale-the-media-nodes) |

### On your own servers { #media-nodes-on-premises }

You add and remove the media nodes yourself:

- **Add one**: `ov stack join --ssh [user@]host --as media`, from the stack's directory. See [Elastic](elastic/on-premises/admin.md#add-a-media-node) or [High Availability](ha/on-premises/admin.md#add-a-media-node).
- **Take one out**: `sudo ov stack leave --this-node --drain --uninstall`, on the media node. See [Elastic](elastic/on-premises/admin.md#take-a-node-out) or [High Availability](ha/on-premises/admin.md#take-a-node-out).

## Scripts and exit codes { #exit-codes }

For scripts:

- `-o json` (or `yaml`, `jsonpath=<expr>`, `go-template=<expr>`) changes the output format.
- `-y` answers yes to the confirmations.
- `--non-interactive` fails instead of asking for a missing value.

The exit codes are:

| Code | Meaning |
| :---: | --- |
| `0` | Success |
| `1` | Error |
| `2` | Usage error |
| `3` | No stack in the directory |
| `4` | Configuration validation failed |
| `5` | There are changes to apply (`plan --detailed-exitcode`, `config file … --dry-run`) |
| `6` | A deploy or join stopped because a required port is closed |
| `7` | The configuration file changed since you read it |
| `8` | `stack test` or `stack check-ports` found a problem |
| `9` | An update stopped because a node lacks disk space |
| `10` | A cloud command stopped because a tool, the session or quota is missing |

## Export the desired state { #export }

`ov stack export` prints `openvidu-stack.yml` with its secrets hidden:

- `--show-secrets` shows them.
- `--out <file>` writes it to a file only you can read.
- `--gitops` replaces the secrets with references, so you can keep the file in Git.
- `--bundle --out <file>` writes a file to adopt the stack from another machine, with `ov stack import -f <file>`.
