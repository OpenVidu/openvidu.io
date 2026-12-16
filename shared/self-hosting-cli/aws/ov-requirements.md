- The [OpenVidu CLI](/docs/self-hosting-cli/install-cli.md#install-the-openvidu-cli).
- An AWS account and the [`aws` CLI :fontawesome-solid-external-link:{.external-link-icon}](https://docs.aws.amazon.com/cli/latest/userguide/getting-started-install.html){:target="_blank"}, **authenticated**: `aws sts get-caller-identity` must succeed. `--aws-profile` selects a named profile.
- A region: `--aws-region`, `$AWS_REGION` or the one set with `aws configure`.
- Permission to create CloudFormation stacks with IAM resources, EC2 instances, Elastic IPs, security groups, S3 buckets and Secrets Manager secrets. On High Availability, also a Network Load Balancer, an ACM certificate and Route 53 records.
- For OpenVidu PRO, your **license**: [create an OpenVidu account :fontawesome-solid-external-link:{.external-link-icon}](/account.md){:target="_blank"} to get one, with a 15-day free trial.

You need no SSH key. On Single Node and Elastic you need no domain to try it either: the stack uses an `sslip.io` name. Use your own domain for anything beyond testing.
