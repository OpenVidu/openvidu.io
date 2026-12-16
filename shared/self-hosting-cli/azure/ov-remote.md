By default, only the stack's directory can drive its machines: if you lose it, you lose control of them. Deploy with **`--remote-state`** to keep that information in Azure too.

Then, from an empty directory on another machine with your Azure credentials:

```bash
ov stack import --cloud azure --azure-resource-group <group> --stack-name <name> \
  --openvidu-pro-license <your-license>
```

`--stack-name` is the name you deployed the stack with, `<name>`. The license is only for PRO, and must be passed again because no secret is kept. From then on you can do everything there, including redeploying and destroying the stack.

??? info "If your organization forbids shared key access"

    `--remote-state` needs shared key access to a storage account. If an Azure Policy denies it, the deploy fails with `RequestDisallowedByPolicy`: deploy without `--remote-state`. If a policy turns it off, the deploy finishes with a warning and keeps no record.

??? info "A stack deployed without `--remote-state`"

    Only the directory that deployed it can change or destroy its machines. If you lose that directory, you can still operate OpenVidu itself (status, logs, configuration) from another one, in any of these ways:

    - `ov stack import --ssh <user>@<master>`, from any master node.
    - `sudo ov stack import --this-node`, on the master node itself.
    - `ov stack import -f <file>`, from a bundle saved earlier with `ov stack export --bundle --out <file>`.
