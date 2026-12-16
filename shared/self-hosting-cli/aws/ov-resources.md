| Resource | Notes |
| --- | --- |
| A CloudFormation stack, `openvidu-<name>` | Holds everything below except the key pair |
| EC2 instances | One for Single Node; master nodes and an auto scaling group of media nodes for Elastic and High Availability |
| Security groups, and an Elastic IP on Single Node and Elastic | The ports OpenVidu needs |
| A Network Load Balancer | High Availability only |
| An S3 bucket and an IAM user for it | Recordings and OpenVidu Meet data. `--aws-app-data-bucket` uses your own. High Availability adds a second one for metrics and logs (`--param S3ClusterDataBucketName=<name>`) |
| A Secrets Manager secret | URL and credentials of the stack |
| An EC2 key pair, `openvidu-<name>-key` | The private key stays in `.openvidu/aws/` |
| The bucket `openvidu-cfn-templates-<account>-<region>` | Holds the templates of every stack of the account in that region |

If a deploy fails halfway, `ov stack destroy --delete-data` in the directory removes what it created.
