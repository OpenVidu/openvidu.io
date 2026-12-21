---
title: "The OpenVidu CLI"
description: "Install the OpenVidu CLI with one command: the single binary that deploys and operates OpenVidu stacks locally, on your own servers and on five clouds."
---

# The OpenVidu CLI

--8<-- "self-hosting-cli/common/cli-chip.md"

The **OpenVidu CLI** (`ov`) deploys and operates OpenVidu stacks. Install it on the machine you deploy from: your workstation or the server itself.

## Install the OpenVidu CLI { #install-the-openvidu-cli }

### Requirements

- A Linux machine, **amd64** or **arm64**. macOS and Windows are not supported yet.
- `curl` or `wget`, `gzip`, and `sha256sum` or `shasum`.

### Install

This installs `ov` 3.10.0 for your user, without `sudo`:

```console
$ curl -fsSL https://get.openvidu.io/cli/3.10.0/install.sh | sh
Installing ov 3.10.0 (linux/amd64) into /home/ubuntu/.local/bin
Downloading https://get.openvidu.io/cli/3.10.0/ov_linux_amd64.gz
Checksum verified
Installed /home/ubuntu/.local/bin/ov
Shell completion (bash): /home/ubuntu/.local/share/bash-completion/completions/ov, for new shells

ov 3.10.0

/home/ubuntu/.local/bin is not in your PATH. Add it with this line, then open a new terminal:
  echo 'export PATH="$HOME/.local/bin:$PATH"' >> ~/.bashrc
Next: ov help stack
```

The installer:

- **Verifies the download** against the `SHA256SUMS` of the version, and installs nothing if the checksum does not match.
- **Puts `ov` in `~/.local/bin`**, replacing the one already there, so the installer of a newer version upgrades it in place.
- **Installs the completion of your shell**: bash, zsh or fish. On zsh, it also prints the `fpath` line to add to `~/.zshrc` if that file lacks it.
- **Prints the line to add to your `PATH`** when `~/.local/bin` is not in it, as above.

These variables change what it does: `OV_VERSION` installs another version, `OV_INSTALL_DIR` another directory, and `OV_NO_COMPLETION=1` leaves the shell completion out. Set them for `sh`:

```bash
curl -fsSL https://get.openvidu.io/cli/3.10.0/install.sh | OV_NO_COMPLETION=1 sh
```

??? details "Install it by hand"

    To install without running a script, download `ov` and its checksums, and check them:

    ```bash
    OV_VERSION=3.10.0
    ARCH=$(uname -m | sed 's/x86_64/amd64/;s/aarch64/arm64/')
    curl -fsSLO https://get.openvidu.io/cli/${OV_VERSION}/ov_linux_${ARCH}.gz
    curl -fsSLO https://get.openvidu.io/cli/${OV_VERSION}/SHA256SUMS
    sha256sum --check --ignore-missing SHA256SUMS
    ```

    The check must print `OK`. Then install it:

    ```bash
    gunzip ov_linux_${ARCH}.gz
    install -D -m 0755 ov_linux_${ARCH} ~/.local/bin/ov
    ```

    `ov completion bash|zsh|fish|powershell` prints the completion script of each shell.

**Each version of `ov` deploys the same version of OpenVidu.** To deploy or update to another version, install the `ov` of that version.

### Getting help

- `ov help stack` lists the commands.
- `ov help stack <command>` shows the flags of one.

## Next steps

- [Choose your deployment](index.md#choose-your-deployment) and follow its installation guide.
- Or try OpenVidu on your own machine first, with a [local deployment](local.md).
