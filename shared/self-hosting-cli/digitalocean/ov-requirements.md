- The [OpenVidu CLI](/docs/self-hosting-cli/install-cli.md#install-the-openvidu-cli).
- A DigitalOcean account with room in its Droplet limit.
- [**Terraform** :fontawesome-solid-external-link:{.external-link-icon}](https://developer.hashicorp.com/terraform/install){:target="_blank"} 1.5.0 or later (1.10.0 with `--remote-state`).
- The [`aws` CLI :fontawesome-solid-external-link:{.external-link-icon}](https://docs.aws.amazon.com/cli/latest/userguide/getting-started-install.html){:target="_blank"}, which `ov` uses to read the stack's Space.
- `$DIGITALOCEAN_TOKEN`: an API token with **read and write** scopes. A read-only token is only detected halfway through the deploy.
- `$SPACES_ACCESS_KEY_ID` and `$SPACES_SECRET_ACCESS_KEY`: your Spaces keys.
- On **Elastic** and **High Availability**, `curl`, `jq` and GNU `base64` on your machine.
- A region: `--do-region` or `$DO_REGION`. It is `ams3` by default.
- Permission to create Droplets, a firewall, a Space and its key, and SSH keys. On Elastic and High Availability, also a VPC and a load balancer.
- For OpenVidu PRO, your **license**: [create an OpenVidu account :fontawesome-solid-external-link:{.external-link-icon}](/account.md){:target="_blank"} to get one, with a 15-day free trial.

You need no SSH key, and no domain to try it: the stack uses an `sslip.io` name. Use your own domain for anything beyond testing.
