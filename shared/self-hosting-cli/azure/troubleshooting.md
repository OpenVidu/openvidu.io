### The vCPU quota blocked the deploy

The deploy stops before creating anything and names the VM family that is short. Request more quota (Azure portal: **Quotas > Compute**), choose [smaller sizes](#what-the-deploy-creates), or deploy in another location.

### A resource group without the `created-by` tag

`ov` refuses to use a resource group it did not create, because destroying the stack would delete everything in it. If an earlier version of `ov` created it, add the tag:

```bash
az group update --name <group> --set tags.created-by=openvidu-cli
```

### High Availability never gets ready with Let's Encrypt

--8<-- "self-hosting-cli/common/ov-cloud-ha-letsencrypt.md"

### The deploy timed out while waiting for OpenVidu

--8<-- "self-hosting-cli/common/ov-cloud-timeout.md"

```bash
ov stack deploy my-stack --cloud azure --mode auto
```

### A create failed partway

--8<-- "self-hosting-cli/common/ov-cloud-failed.md"

### Log in to a machine

From the stack's directory, with the SSH key the deploy created for the stack (on Elastic and High Availability, log in to a master node):

```bash
ssh -i .openvidu/azure/ov-my-stack-key.pem ubuntu@<address>
```

### No media, but every service is healthy

--8<-- "self-hosting-cli/common/ov-cloud-no-media.md"
