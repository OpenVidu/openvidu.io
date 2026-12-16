### The CloudFormation stack failed to create

The error comes from your own `aws` CLI: a bad parameter, a missing permission or an account limit, for which you can request more quota or choose a smaller size.

--8<-- "self-hosting-cli/common/ov-cloud-failed.md"

### The deploy timed out while waiting for OpenVidu

--8<-- "self-hosting-cli/common/ov-cloud-timeout.md"

```bash
ov stack deploy <name> --cloud aws --mode auto
```

To see what happened in the machine, [log in to it](#access-openvidu) and read `/var/log/cloud-init-output.log`.

### The stack name is still in use

Secrets Manager keeps a deleted secret for several days. Deploy with another name or region, or free the name with `aws secretsmanager delete-secret --secret-id <secret> --force-delete-without-recovery`, where `<secret>` is the name on the `credentials:` line of the deploy.

### No media, but every service is healthy

--8<-- "self-hosting-cli/common/ov-cloud-no-media.md"
