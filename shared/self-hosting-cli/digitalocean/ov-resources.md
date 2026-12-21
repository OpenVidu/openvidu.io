Everything the deploy creates in your account:

| Resource | Notes |
| --- | --- |
| Droplets | One for Single Node; master nodes and an autoscaling pool of media nodes for Elastic and High Availability |
| A firewall | The ports OpenVidu needs |
| A VPC | Elastic and High Availability only |
| A load balancer | High Availability only |
| A Space and its key | Recordings, OpenVidu Meet data and the credentials of the stack. `--param spaceName=<name>` uses your own. High Availability has a second one for metrics and logs (`spaceAppDataName` and `spaceClusterDataName`) |
| An SSH key pair | See [Log in to a machine](#log-in-to-a-machine) |

If a deploy fails halfway, `ov stack destroy --delete-data` in the stack's directory removes what it created.
