`ov` shows its plan and asks before creating anything. The deploy:

1. Creates an SSH key pair for the stack (`.openvidu/aws/`).
2. Renders the CloudFormation template and stages it in an S3 bucket, `openvidu-cfn-templates-<account>-<region>`.
3. Chooses the network: the region's default VPC, unless you pass another.
4. Creates the CloudFormation stack `openvidu-<name>` with the machines, and the DNS record when your domain is in Route 53.
5. Waits until OpenVidu is up and registers the stack in your directory.

It takes about 10 minutes on a Single Node, and ends by printing the URL of the stack and the command that reads its credentials.

If the region does not offer the default instance type, the deploy uses an equivalent one and says so.
