---
title: "Change OpenVidu configuration with the OpenVidu CLI"
description: "View, get, set and unset an OpenVidu stack's configuration with the OpenVidu CLI, work on whole service files, manage secrets and preview every change."
---

# How to change OpenVidu configuration

--8<-- "self-hosting-cli/common/cli-chip.md"

`ov stack config` reads and changes the configuration of a **running** stack. Run it from [the stack's directory](../index.md#the-stack-directory), the `./<name>` that `ov stack deploy <name>` created, or from anywhere with `--dir <path>`. It restarts only the services a change affects.

The configuration is the file **`openvidu.yaml`**, plus one file for each service that needs it (`livekit.yaml`, `caddy.yaml`…). It is the same on every deployment; only [where it is stored](#where-the-configuration-lives) changes.

!!! info "There is no `openvidu.env` here"

    Use `ov stack config set` instead of editing it on each node. The names you know, such as `DOMAIN_NAME`, still work. For a deployment made with scripts, see [its own guide](../../self-hosting/configuration/changing-config.md).

## View, get, set, unset { #view-get-set-unset }

`ov stack config view` shows the whole configuration, with the secrets hidden unless you add `--show-secrets`. `ov stack config get` reads one value. Any of these names works:

```bash
ov stack config get domain.name               # the path in openvidu.yaml
ov stack config get openviduStack.domain.name # the model key
ov stack config get DOMAIN_NAME               # the openvidu.env name
```

The name of the deploy flag (`domain-name`) works too. `config get` prints secrets in plain text.

`ov stack config set` changes one or more values:

```bash
ov stack config set dashboard-admin-password=<a-new-password>
```

- `--dry-run` shows what would change and restart, without doing it.
- `ov stack config unset <key>` goes back to the default value.
- `ov stack config edit` opens `openvidu.yaml` in your editor.

The certificate is changed the same way. For your own certificate, give the paths of its PEM files:

```bash
ov stack config set certificate-type=owncert \
  owncert-public-key=/home/me/fullchain.pem owncert-private-key=/home/me/privkey.pem
```

The credentials of MongoDB, and the initial administrator and API key of OpenVidu Meet, cannot be changed on a running stack.

## Service files { #service-files }

Each service file holds what only that service reads, such as `livekit.yaml` for the media server or `meet.env` for OpenVidu Meet:

| Command | What it does |
| --- | --- |
| `ov stack config file ls` | Lists the files and the services that read them. |
| `ov stack config file get <doc> [--out <file>]` | Prints a file, or saves it. |
| `ov stack config file edit <doc>` | Opens it in your editor, and applies it when you save. |
| `ov stack config file diff <file>` | Compares your file with the one of the stack. |
| `ov stack config file apply <file> [--as <doc>]` | Checks your file and applies it. |

If someone changed the file since you read it, `apply` stops. `--force` applies it anyway.

## Preview a change { #preview-a-change }

`ov stack plan` shows what a deploy would change and which services would restart, without doing it:

```console
$ ov stack plan --turn-domain-name turn.example.com
KEY                             CHANGE   NEW                IMPACT
openviduStack.turnDomain.name   added    turn.example.com   appRestart

restart: [caddy-proxy ov-livekit-server]
```

In a pipeline, `--detailed-exitcode` exits with `5` if there are changes.

## Where the configuration lives { #where-the-configuration-lives }

=== "OpenVidu **COMMUNITY**{ .openvidu-tag .openvidu-community-tag }"

    In the files of the server, under `/opt/openvidu/config/`. You can also edit them by hand with `sudo` and run `sudo systemctl restart openvidu`.

    The `openvidu-stack.yml` of your directory is a copy. Before deploying again, `ov stack plan` shows if it differs from the server, and `ov stack import --ssh … --replace` refreshes it.

=== "OpenVidu **PRO**{ .openvidu-tag .openvidu-pro-tag }"

    In the stack itself, shared by every administrator.

=== "Local"

    In `config/` of the stack's directory: `config/openvidu.yaml` and the service files. If you edit a file by hand, apply it with `ov stack deploy` from that directory.

See also the [settings only one edition has](in-depth.md#settings-only-one-edition-has).

## Secrets { #secrets }

`ov` generates every credential and saves it in `openvidu-stack.yml`. Keep that file and the `.openvidu/` directory private.

To share the configuration, use `ov stack export`, which hides the secrets: see [Export the desired state](../operations.md#export).

## Troubleshooting configuration

If a change does not take effect or a service fails to start:

1. Check the state of the services. One that stays `restarting` or `failed` usually has a wrong value:

    ```bash
    ov stack status
    ```

2. Read the logs of that service:

    ```bash
    ov stack logs livekit-server -f
    ```

3. Compare your configuration with the one of the stack:

    ```bash
    ov stack plan
    ```
