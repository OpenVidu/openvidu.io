`ov` shows its plan and asks before creating anything. The deploy:

1. Renders the Terraform template and its variables into `.openvidu/digitalocean/`.
2. Creates the machines with Terraform.
3. Waits until OpenVidu is up and registers the stack in your directory.

It takes about 1 minute for the machines, plus the installation of OpenVidu, and ends by printing the URL of the stack and the command that reads its credentials.

A Single Node uses an `s-4vcpu-8gb` Droplet by default (4 vCPU, 8 GB, 160 GB of disk). `--param instanceType=<slug>` changes it.
