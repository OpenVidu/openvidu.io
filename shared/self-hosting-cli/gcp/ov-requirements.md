- The [OpenVidu CLI](/docs/self-hosting-cli/install-cli.md#install-the-openvidu-cli).
- A Google Cloud project: `--gcp-project`, `$GCP_PROJECT_ID` or the one configured in `gcloud`.
- [**Terraform** 1.5.0 or later :fontawesome-solid-external-link:{.external-link-icon}](https://developer.hashicorp.com/terraform/install){:target="_blank"}.
- The [`gcloud` CLI :fontawesome-solid-external-link:{.external-link-icon}](https://cloud.google.com/sdk/docs/install){:target="_blank"}, signed in **twice**: `gcloud auth login` for `ov`, and `gcloud auth application-default login` for Terraform.
- Permission to create Compute Engine instances, a static address, firewall rules, a Cloud Storage bucket, service accounts and Secret Manager secrets.
- On **COMMUNITY**{ .openvidu-tag .openvidu-community-tag }, permission to create service-account keys. The deploy fails if your organization blocks them with the policy `iam.disableServiceAccountKeyCreation`.
- For OpenVidu PRO, your **license**: [create an OpenVidu account :fontawesome-solid-external-link:{.external-link-icon}](/account.md){:target="_blank"} to get one, with a 15-day free trial.

`ov` checks Terraform, `gcloud`, your session and the quotas before it creates anything. You need no SSH key, and no domain to try it: the stack uses an `sslip.io` name. Use your own domain for anything beyond testing.

??? info "Advanced: region, zone and other Terraform credentials"

    - `--gcp-region` is `europe-west2` by default, and `--gcp-zone` the first zone of the region.
    - Terraform can use credentials of its own instead of the application default ones: set `$GOOGLE_APPLICATION_CREDENTIALS`, `$GOOGLE_CREDENTIALS`, `$GOOGLE_CLOUD_KEYFILE_JSON` or `$GOOGLE_OAUTH_ACCESS_TOKEN`.
