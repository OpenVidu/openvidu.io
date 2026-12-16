`ov` shows its plan and asks before creating anything. The deploy:

1. Renders the Terraform template and its variables into `.openvidu/gcp/`.
2. Creates the machines with Terraform.
3. Waits until OpenVidu is up and registers the stack in your directory.

It takes about 2 minutes for the machines, plus the installation of OpenVidu, and ends by printing the URL of the stack and the command that reads its credentials.

A Single Node uses an `e2-standard-4` instance by default. `--param instanceType=<type>` changes it.
