---
title: "The OpenVidu CLI"
description: "Install the OpenVidu CLI, the single binary that deploys and operates OpenVidu locally, on your own servers and on five clouds."
---

# The OpenVidu CLI

--8<-- "self-hosting-cli/common/cli-chip.md"

The **OpenVidu CLI** (`ov`) deploys and operates OpenVidu. Install it on the machine you deploy from: your workstation or the server itself. See [How OpenVidu is deployed](index.md#how-openvidu-is-deployed) to know how it works.

## Install the OpenVidu CLI { #install-the-openvidu-cli }

### Requirements

- A Linux machine, **amd64** or **arm64**. macOS and Windows are not supported yet.
- `curl`, `gunzip` and `sha256sum`.

### Download and verify

```bash
OV_VERSION=3.10.0
ARCH=$(uname -m | sed 's/x86_64/amd64/;s/aarch64/arm64/')
curl -fsSLO https://get.openvidu.io/cli/${OV_VERSION}/ov_linux_${ARCH}.gz
curl -fsSLO https://get.openvidu.io/cli/${OV_VERSION}/SHA256SUMS
sha256sum --check --ignore-missing SHA256SUMS
```

The check must print `OK`:

```console
$ sha256sum --check --ignore-missing SHA256SUMS
ov_linux_amd64.gz: OK
```

### Install

```bash
gunzip ov_linux_${ARCH}.gz
sudo install -m 0755 ov_linux_${ARCH} /usr/local/bin/ov
```

Check that it runs:

```console
$ ov version
ov 3.10.0
```

**Each version of `ov` deploys the same version of OpenVidu.** To deploy or update to another version, install the `ov` of that version.

### Shell completion

```bash
ov completion bash | sudo tee /etc/bash_completion.d/ov > /dev/null
```

`ov completion` also generates scripts for `zsh`, `fish` and `powershell`.

### Getting help

- `ov help stack` lists the commands.
- `ov help stack <command>` shows the flags of one.

## Next steps

- [Choose a deployment type](../self-hosting/deployment-types.md) and follow its installation guide.
- Or try OpenVidu on your own machine first, with a [local deployment](local.md).
