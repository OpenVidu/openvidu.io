### Log in to a machine { #log-in-to-a-machine }

You need it only to look inside a machine. From the stack's directory:

=== "OpenVidu **COMMUNITY**{ .openvidu-tag .openvidu-community-tag }"

    ```bash
    ssh -i .openvidu/oracle/openvidu-my-stack-key.pem ubuntu@<address>
    ```

=== "OpenVidu **PRO**{ .openvidu-tag .openvidu-pro-tag }"

    The key is in Object Storage. The first command prints where, as `<bucket>/<object>`:

    ```bash
    terraform -chdir=.openvidu/oracle output -raw ssh_private_key_object
    oci os object get --bucket-name <bucket> --name <object> --file openvidu-key.pem
    chmod 600 openvidu-key.pem
    ssh -i openvidu-key.pem ubuntu@<master's public address>
    ```

### The deploy waits until it times out { #the-deploy-waits-until-it-times-out }

The machine probably could not write its secrets in the vault. [Log in to the master node](#log-in-to-a-machine) and read `/var/log/cloud-init-output.log`. `LimitExceeded` means the vault is full: use another one with `--oci-vault`, or leave that flag out so the stack creates its own.

Once fixed, run the deploy again. It continues where it was:

```bash
ov stack deploy my-stack --cloud oracle --mode auto
```

### What the stack publishes cannot be read { #what-the-stack-publishes-cannot-be-read }

Your Oracle user may not read secrets. Ask the administrator of the tenancy for the permission the error prints: `allow group <group> to read secret-family in compartment id <ocid>`.

### A name is already in use { #a-name-is-already-in-use }

Another stack with that name exists in the compartment, or an earlier attempt left something. Deploy with another name (`--param stackName=<name>`), import the other stack with `ov stack import`, or delete what was left.

### A quota blocked the deploy { #a-quota-blocked-the-deploy }

The deploy stops before creating anything and names what does not fit. Ask Oracle for higher limits (console: **Governance & Administration → Limits, Quotas and Usage**), deploy in another region, delete a Customer Secret Key you no longer use, or choose smaller shapes: the message names the parameters.

### High Availability never gets ready with Let's Encrypt { #ha-never-gets-ready-with-lets-encrypt }

--8<-- "self-hosting-cli/common/ov-cloud-ha-letsencrypt.md"

### A create failed partway { #a-create-failed-partway }

--8<-- "self-hosting-cli/common/ov-cloud-failed.md"

### No media, but every service is healthy { #no-media-but-every-service-is-healthy }

--8<-- "self-hosting-cli/common/ov-cloud-no-media.md"
