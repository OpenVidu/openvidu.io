### The project has no `default` network

Create it, or pass another one with `--param network=<name>` (and `--param subnetwork=<name>` if it is in custom subnet mode):

```bash
gcloud compute networks create default --subnet-mode=auto --project=my-project
```

### A quota blocked the deploy

The deploy stops before creating anything and names each quota that is short. Request more (Google Cloud console: **IAM & Admin > Quotas**), deploy in another region, or choose smaller machines: the message names the parameters.

### Service-account key creation is blocked (COMMUNITY)

Your organization applies the policy `iam.disableServiceAccountKeyCreation`. Allow key creation in the project. PRO does not need it.

### The deploy timed out while waiting for OpenVidu

--8<-- "self-hosting-cli/common/ov-cloud-timeout.md"

```bash
ov stack deploy my-stack --cloud gcp --mode auto
```

### A create failed partway

--8<-- "self-hosting-cli/common/ov-cloud-failed.md"

### High Availability never gets ready with Let's Encrypt

--8<-- "self-hosting-cli/common/ov-cloud-ha-letsencrypt.md"

### The state bucket already keeps another stack's state

With `--remote-state`, another stack with the same name was deployed from another directory. Operate that one with [`ov stack import`](/docs/self-hosting-cli/single-node/gcp/admin.md#operate-from-another-machine), or deploy this one with another name (`--param stackName=<name>`).

### Log in to a machine

From the stack's directory (on Elastic and High Availability, log in to a master node):

=== "OpenVidu **COMMUNITY**{ .openvidu-tag .openvidu-community-tag }"

    ```bash
    ssh -i .openvidu/gcp/openvidu-my-stack-key.pem ubuntu@<address>
    ```

=== "OpenVidu **PRO**{ .openvidu-tag .openvidu-pro-tag }"

    `terraform -chdir=.openvidu/gcp output -raw ssh_command` prints the exact command:

    ```bash
    gcloud compute ssh <instance-name> --zone <zone> --project my-project
    ```

### No media, but every service is healthy

--8<-- "self-hosting-cli/common/ov-cloud-no-media.md"
