### The account cannot hold the stack

The deploy stops before creating anything and names what is short. Ask DigitalOcean for a higher Droplet limit, delete Droplets you no longer use, or deploy in another region with `--do-region`.

### The stack name is too long for its Spaces

`openvidu-<name>` takes at most 34 characters on High Availability and 38 on the other deployments. Use a shorter name.

### The Spaces region has no Spaces

Not every region offers Spaces. Choose one that does with `--do-spaces-region`.

### High Availability never gets ready with Let's Encrypt

--8<-- "self-hosting-cli/common/ov-cloud-ha-letsencrypt.md"

### No media, but every service is healthy

--8<-- "self-hosting-cli/common/ov-cloud-no-media.md"

### The deploy timed out while waiting for OpenVidu

--8<-- "self-hosting-cli/common/ov-cloud-timeout.md"

```bash
ov stack deploy <name> --cloud digitalocean --mode auto
```

### A create failed partway

--8<-- "self-hosting-cli/common/ov-cloud-failed.md"

### I lost the stack's directory

See [Operate from another machine](/docs/self-hosting-cli/single-node/digitalocean/admin.md#operate-from-another-machine).
