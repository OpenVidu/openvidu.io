- The [OpenVidu CLI](/docs/self-hosting-cli/install-cli.md#install-the-openvidu-cli).
- An Oracle Cloud tenancy and the OCID of a compartment: `--oci-compartment` or `$OCI_COMPARTMENT_OCID`.
- [**Terraform** :fontawesome-solid-external-link:{.external-link-icon}](https://developer.hashicorp.com/terraform/install){:target="_blank"} 1.5.0 or later (1.12.0 with `--remote-state`).
- The [`oci` CLI :fontawesome-solid-external-link:{.external-link-icon}](https://docs.oracle.com/en-us/iaas/Content/API/SDKDocs/cliinstall.htm){:target="_blank"}, configured with your **OCI API key**. On Elastic and High Availability, `jq` as well.
- Permission to create compute instances, networks, an Object Storage bucket, a Customer Secret Key, a KMS vault, and dynamic groups and policies in the tenancy, and to read the secrets of the stack. On Elastic and High Availability, also an instance pool and a Functions application.
- **A free Customer Secret Key.** Each stack uses one and Oracle allows **two per user**, so one user can run at most two stacks.
- For OpenVidu PRO, your **license**: [create an OpenVidu account :fontawesome-solid-external-link:{.external-link-icon}](/account.md){:target="_blank"} to get one, with a 15-day free trial.

You need no SSH key, and no domain to try it: the stack uses an `sslip.io` name. Use your own domain for anything beyond testing.

??? info "Advanced: vault, tenancy and region"

    - Each stack creates a vault for its secrets, and Oracle takes at least 7 days to delete one. To share a vault of yours between stacks, pass `--oci-vault <ocid>`.
    - The tenancy, user and region come from your `oci` profile. `--oci-tenancy`, `--oci-user` and `--oci-region` change them.
