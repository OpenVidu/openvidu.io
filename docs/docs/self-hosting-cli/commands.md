---
title: "Command reference and glossary of the OpenVidu CLI"
description: "Every command of the OpenVidu CLI at a glance: what each one does, an example you can copy, and what the words of the documentation mean."
---

# Command reference and glossary

--8<-- "self-hosting-cli/common/cli-chip.md"

The commands of `ov`, in one page. Run them from [the stack's directory](index.md#the-stack-directory). Those marked with :material-eye: only read: they never change the stack.

`ov help stack <command>` shows all the options of one.

## See how the stack is { #see }

| Command | What it does |
| --- | --- |
| `ov stack status` :material-eye: | The state of each service and node. `--wait` waits until everything is ready. |
| `ov stack test` :material-eye: | Checks that every service is ready. |
| `ov stack logs meet -f` :material-eye: | The logs of a service, as they come. `--since 30m` shows the last half hour. |
| `ov stack describe` :material-eye: | The addresses, the nodes and the services. |
| `ov stack check-ports` | Checks that the ports reach the server. See [Ports](operations.md#ports). |
| `ov stack ports` :material-eye: | The ports of a local stack. |

## Start and stop { #start-and-stop }

| Command | What it does |
| --- | --- |
| `ov stack restart meet` | Restarts one service. Without a name, the whole stack. |
| `ov stack stop meet` | Stops one service, or the whole stack. |
| `ov stack start meet` | Starts it again. |

## Change the configuration { #change }

See [How to change OpenVidu configuration](configuration/changing-config.md).

| Command | What it does |
| --- | --- |
| `ov stack config view` :material-eye: | The whole configuration, with the passwords hidden. |
| `ov stack config get domain-name` :material-eye: | One value. |
| `ov stack config set domain-name=<domain>` | Changes a value, and restarts what uses it. |
| `ov stack config unset <key>` | Puts back the default value. |
| `ov stack config edit` | Opens the configuration in your editor. |
| `ov stack config file ls` :material-eye: | The files you can change. |
| `ov stack config file get livekit.yaml --out livekit.yaml` :material-eye: | Downloads a file. |
| `ov stack config file diff livekit.yaml` :material-eye: | Compares your file with the one of the stack. |
| `ov stack config file apply livekit.yaml` | Uploads your file. |
| `ov stack config file edit livekit.yaml` | Opens a file in your editor. |

## Turn features on and off { #features }

See [Enable and disable modules](how-to-guides/enable-disable-modules.md).

| Command | What it does |
| --- | --- |
| `ov stack module ls` :material-eye: | The modules, and which ones are on. |
| `ov stack module add ingress` | Turns one on. |
| `ov stack module rm ingress` | Turns it off. |
| `ov stack agent ls` :material-eye: | The AI agents. |
| `ov stack agent enable speech-processing` | Turns one on. `disable` turns it off. |

## Create, update and remove { #life }

| Command | What it does |
| --- | --- |
| `ov stack deploy my-stack` | Creates a stack, or applies its changes if it exists. See [Choose your deployment](index.md#choose-your-deployment). |
| `ov stack plan` :material-eye: | What a deploy would change. |
| `ov stack update` | Installs the version of your `ov`. See [Upgrade](upgrade.md). |
| `ov stack import my-stack --ssh ubuntu@<server>` | Creates the directory of a stack that already runs. |
| `ov stack export` :material-eye: | Prints the description of the stack. See [Export](operations.md#export). |
| `ov stack destroy --keep-data` | Removes the stack and keeps its data. With `--delete-data`, **deletes everything**. |

## Add and remove servers { #servers }

For Elastic and High Availability on your own servers.

| Command | What it does |
| --- | --- |
| `ov stack join --ssh ubuntu@<server> --as media` | Adds a media node. |
| `sudo ov stack join-info` :material-eye: | On a master node: what another server needs to join. |
| `sudo ov stack leave --this-node --drain` | On a media node: takes it out when its rooms end. |

## Options you can add { #options }

| Option | What it does |
| --- | --- |
| `--dry-run` | On the commands that change something: shows what would change, and changes nothing. |
| `-y` | Does not ask for confirmation. |
| `--dir <path>` | Uses the stack of another directory: `ov --dir ~/my-stack stack status`. |
| `-o json` | Prints the result as JSON, for scripts. See [Scripts and exit codes](operations.md#exit-codes). |

## What each word means { #words }

| Word | Meaning |
| --- | --- |
| **Stack** | An OpenVidu that runs: all its services together, on one or several servers. |
| **Stack directory** | The directory on your machine that describes a stack. The commands work on the stack of the directory you are in. |
| **Service** | Each program of the stack, such as the media server (`ov-livekit-server`) or OpenVidu Meet (`ov-meet`). |
| **Module** | A feature you can turn on or off. It can need several services. |
| **Agent** | A program that enters the rooms and adds AI, such as live captions. |
| **Node** | Each server of the stack. |
| **Master node** | A server with the web, the database and the recordings. Elastic has one, and High Availability four. |
| **Media node** | A server that only carries the audio and video. Elastic and High Availability add more of them to support more users. |
| **Egress** | What records rooms, and streams them to other platforms. |
| **Ingress** | What brings streams from outside into a room, for example from OBS. |
