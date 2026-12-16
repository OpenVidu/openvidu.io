`ov` shows its plan and asks before creating anything. The deploy:

1. Renders the Terraform template and its variables into `.openvidu/oracle/`.
2. Creates the machines with Terraform.
3. Waits until OpenVidu is up and registers the stack in your directory.

It takes about 3 minutes for the machines, plus the installation of OpenVidu, and ends by printing the URL of the stack and the command that reads its credentials.

A Single Node uses a `VM.Standard.E4.Flex` instance with 4 OCPUs by default, with 8 GB of memory on COMMUNITY and 16 GB on PRO. `--param instanceType=<shape>`, `--param instanceOCPUs=<n>` and `--param instanceMemory=<gb>` change it.
