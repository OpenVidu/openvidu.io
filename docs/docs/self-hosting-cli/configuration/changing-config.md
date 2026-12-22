---
title: "Change OpenVidu configuration with the OpenVidu CLI"
description: "Change the configuration of an OpenVidu stack step by step: one setting, or a whole file, in your editor or downloaded and uploaded again."
---

# How to change OpenVidu configuration

--8<-- "self-hosting-cli/common/cli-chip.md"

This guide goes step by step: change one setting, edit a whole file, see what a change does before making it, and go back if something goes wrong. You need a [running stack](../index.md).

Run every command from [the stack's directory](../index.md#the-stack-directory), the one `ov stack deploy` created:

```bash
cd my-stack
```

## How the configuration is organized { #how-the-configuration-is-organized }

There are two kinds of files:

- **`openvidu.yaml`** has the general settings: the domain, the certificate, the passwords, the modules.
- **One file for each service** has what only that service uses. For example, `livekit.yaml` is for the media server, and `meet.env` is for OpenVidu Meet.

| I want to… | Use |
| --- | --- |
| Change one general setting | [`ov stack config set`](#view-get-set-unset) |
| Edit a file in my editor | [`ov stack config file edit`](#edit-a-file) |
| Download a file, change it and upload it | [`ov stack config file get` and `apply`](#download-change-upload) |

With any of them, `ov` checks your change before applying it, and restarts only the services that use it. A service that restarts stops for a moment: restarting the media server cuts the rooms in progress. You do not need to restart anything yourself; if you ever want to, see [Restart a service](../operations.md#start-stop-and-restart).

!!! info "There is no `openvidu.env` here"

    If you come from a deployment made with scripts, the names you know, such as `DOMAIN_NAME`, still work with `ov stack config`. That deployment has [its own guide](../../self-hosting/configuration/changing-config.md).

## Change one setting { #view-get-set-unset }

As an example, change the password of OpenVidu Dashboard.

**1. See the current configuration.** Passwords are shown as `***`:

```bash
ov stack config view
```

**2. Check what the change would do.** `--dry-run` changes nothing. The line `restart` names the services that would restart:

```console
$ ov stack config set dashboard-admin-password=<new-password> --dry-run
…
# secrets changed (shown as ***): credentials.dashboardAdminPassword

restart: [caddy-proxy ov-dashboard]
(dry run — nothing changed)
```

**3. Make the change.** It is the same command without `--dry-run`:

```bash
ov stack config set dashboard-admin-password=<new-password>
```

**4. Check that everything is running:**

```bash
ov stack status
```

To go back to the default value of a setting, use `ov stack config unset <setting>`. The [reference](reference.md) lists the settings.

More about settings:

- `ov stack config get <setting>` prints one value, passwords included.
- A setting has several names, and any of them works: `domain-name`, `domain.name` or `DOMAIN_NAME`.
- You can change several at once: `ov stack config set <setting>=<value> <setting>=<value>`.
- To use your own certificate, give the paths of its PEM files:

    ```bash
    ov stack config set certificate-type=owncert \
      owncert-public-key=/home/me/fullchain.pem owncert-private-key=/home/me/privkey.pem
    ```

- The credentials of MongoDB, and the initial administrator and API key of OpenVidu Meet, cannot be changed on a running stack.

## Edit a file { #service-files }

As an example, make the media server write more detailed logs. That setting is in `livekit.yaml`. This lists all the files, and the services that use each one:

```bash
ov stack config file ls
```

You can edit a file in two ways.

### In your editor { #edit-a-file }

**1. Choose your editor.** `ov` opens `nano`, or `vi` if you do not have it. To use another one, set `EDITOR`. For example, for Visual Studio Code:

```bash
export EDITOR="code --wait"
```

That lasts until you close the terminal. To keep it for the next ones, add the line to your `~/.bashrc` (or `~/.zshrc`).

**2. Open the file:**

```bash
ov stack config file edit livekit.yaml
```

**3. Change what you need.** Here, in the section `logging`, change `level: info` to `level: debug`.

**4. Save and close the editor.** In `nano`: `Ctrl+O`, `Enter`, `Ctrl+X`. `ov` applies the change right away, and shows what changed and what restarts:

```console
-    level: info
+    level: debug
…
restart: [ov-livekit-server]
✔ updated livekit.yaml
```

If you close the editor without changing anything, nothing happens.

### Download it, change it and upload it { #download-change-upload }

This does the same in separate steps. Use it to look at the change calmly before applying it, or to edit with a graphical editor.

**1. Download the file:**

```bash
ov stack config file get livekit.yaml --out livekit.yaml
```

**2. Keep a copy**, in case you want to go back:

```bash
cp livekit.yaml livekit.backup.yaml
```

**3. Open `livekit.yaml` with any editor**, make your change and save it. Leave the rest of the file as it is: you upload all of it, not only the part you changed.

**4. See what is going to change.** Lines with `-` go away, lines with `+` are new, and `restart` names the services that would restart. Nothing changes yet:

```console
$ ov stack config file diff livekit.yaml
…
     # Default: info.
-    level: info
+    level: debug
…
restart: [ov-livekit-server]
```

**5. Upload it:**

```console
$ ov stack config file apply livekit.yaml
…
restart: [ov-livekit-server]
✔ updated livekit.yaml
```

**6. Check that everything is running:**

```bash
ov stack status
```

To go back, upload your copy. `--as` says which file it is, because its name is different:

```bash
ov stack config file apply livekit.backup.yaml --as livekit.yaml
```

!!! warning "`openvidu.yaml` has your passwords"

    Downloaded with `--out`, it contains the real ones. Do not share it, and delete it when you finish.

## What if I make a mistake? { #what-if-i-make-a-mistake }

- **The file is not valid.** `ov` says what is wrong and leaves the stack as it was:

    ```console
    $ ov stack config file apply livekit.yaml
    ov: livekit.yaml: rendered, it is not valid YAML: yaml: line 2: did not find expected node content
    ```

    With `config file edit`, your changes are not lost: `ov` tells you where it kept them.

- **Someone else changed the file while you were editing it.** `ov` stops, so you do not overwrite their work. Download it again and repeat your change. `--force` uploads yours anyway.
- **A service does not start after the change.** See [Troubleshooting](#troubleshooting-configuration).

## Preview a new deploy { #preview-a-change }

`ov stack deploy` can also change the configuration. `ov stack plan` accepts the same options, and shows what the deploy would change without doing it:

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

This is about a change you have just made. For any other problem, see [Something does not work](../troubleshooting.md).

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
