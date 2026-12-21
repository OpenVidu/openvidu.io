By default, only the stack's directory can drive its machines: if you lose it, you lose control of them. Deploy with **`--remote-state`** to keep that information in Oracle Cloud too. It needs Terraform 1.12.0 or later.

Then, on another machine with your Oracle Cloud credentials, this creates `./my-stack` and imports the stack into it:

```bash
ov stack import my-stack --cloud oracle --stack-name openvidu-my-stack --oci-region eu-madrid-1 \
  --oci-compartment ocid1.compartment.oc1..<compartment> --openvidu-pro-license <your-license>
```

`--stack-name` is the name on the `record:` line of the deploy, `openvidu-<name>`. The license is only for PRO, and must be passed again because no secret is kept. From then on, that directory does everything, including redeploying and destroying the stack.

??? info "A stack deployed without `--remote-state`"

    Only the directory that deployed it can change or destroy its machines. If you lose that directory, you can still operate OpenVidu itself (status, logs, configuration) from another one, in any of these ways:

    - `ov stack import my-stack --ssh <user>@<master>`, from any master node.
    - `sudo ov stack import --this-node`, on the master node itself.
    - `ov stack import my-stack -f <file>`, from a bundle saved earlier with `ov stack export --bundle --out <file>`.
