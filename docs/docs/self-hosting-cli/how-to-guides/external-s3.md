---
title: "Use external S3 for recordings with the OpenVidu CLI"
description: "Store OpenVidu recordings in an S3 provider of your choice instead of the bundled MinIO, configured with the OpenVidu CLI and kept out of the config file."
---

# Configuring external S3 for OpenVidu recordings

--8<-- "self-hosting-cli/common/cli-chip.md"

OpenVidu stores recordings in MinIO by default. This guide changes it to an external S3 provider.

!!! info

    On a cloud, the OpenVidu CLI already uses its object storage. **You do not need this guide.**

## Configuration

Set the parameters of your provider from the stack's directory:

```bash
ov stack config set \
  EXTERNAL_S3_ENDPOINT=<YOUR_S3_HTTP_ENDPOINT> \
  EXTERNAL_S3_ACCESS_KEY=<YOUR_S3_ACCESS_KEY> \
  EXTERNAL_S3_SECRET_KEY=<YOUR_S3_SECRET_KEY> \
  EXTERNAL_S3_REGION=<YOUR_S3_REGION> \
  EXTERNAL_S3_PATH_STYLE_ACCESS=<YOUR_S3_PATH_STYLE_ACCESS> \
  EXTERNAL_S3_BUCKET_APP_DATA=<YOUR_APP_DATA_BUCKET>
```

**Parameter Details:**

- `EXTERNAL_S3_ENDPOINT`: HTTP endpoint of your S3 provider.
- `EXTERNAL_S3_ACCESS_KEY`: Access key for your S3 provider.
- `EXTERNAL_S3_SECRET_KEY`: Secret key for your S3 provider.
- `EXTERNAL_S3_REGION`: Region of your S3 provider.
- `EXTERNAL_S3_PATH_STYLE_ACCESS`: Use path-style access for the S3 bucket (`true` or `false` based on provider requirements).
- `EXTERNAL_S3_BUCKET_APP_DATA`: Bucket for storing OpenVidu recordings and data related to the OpenVidu Meet service.
- `externalS3.clusterDataBucket` (High Availability only): Bucket for metrics and logs. It can only be set when you deploy, with `--set openviduStack.externalS3.clusterDataBucket=<YOUR_CLUSTER_DATA_BUCKET>`.

!!! info

    The bundled MinIO is then not started, unless you enable the `v2compatibility` module, which always keeps its recordings there.

## Example with AWS S3

For a bucket named `my-openvidu-bucket` in `eu-west-1`:

```bash
ov stack config set \
  EXTERNAL_S3_ENDPOINT=https://s3.eu-west-1.amazonaws.com \
  EXTERNAL_S3_ACCESS_KEY=<YOUR_AWS_ACCESS_KEY> \
  EXTERNAL_S3_SECRET_KEY=<YOUR_AWS_SECRET_KEY> \
  EXTERNAL_S3_REGION=eu-west-1 \
  EXTERNAL_S3_PATH_STYLE_ACCESS=true \
  EXTERNAL_S3_BUCKET_APP_DATA=my-openvidu-bucket
```

!!! warning

    With AWS S3, `EXTERNAL_S3_ENDPOINT` must include the region.

## About the Path-Style parameter

`true` uses [path-style access :fontawesome-solid-external-link:{.external-link-icon}](https://docs.aws.amazon.com/AmazonS3/latest/userguide/VirtualHosting.html){:target="_blank"}, and `false` virtual-hosted-style access. The value depends on the provider:

| S3 Provider | `EXTERNAL_S3_PATH_STYLE_ACCESS` Value |
|-------------|--------------------------------------|
| AWS S3      | `true` or `false`  Recommend `true` |
| MinIO | `false` |
| DigitalOcean Spaces | `false` |

`false` usually works. If not, check the documentation of your provider.

## Server-Side Encryption

You can also encrypt the recordings. It does not apply to metrics and logs, nor to the recordings of V2 Compatibility, which stay in MinIO:

```bash
ov stack config set \
  EXTERNAL_S3_SSE_TYPE=<YOUR_SSE_TYPE> \
  EXTERNAL_S3_SSE_KMS_KEY_ID=<YOUR_KMS_KEY_ID> \
  EXTERNAL_S3_SSE_KMS_ENCRYPTION_CONTEXT=<YOUR_KMS_ENCRYPTION_CONTEXT>
```

**Parameter Details:**

- `EXTERNAL_S3_SSE_TYPE`: The server-side encryption algorithm to use. Supported values are:
    - `SSE-S3`: Server-side encryption with S3 managed keys (AES256).
    - `SSE-KMS`: Server-side encryption with AWS KMS managed keys.
- `EXTERNAL_S3_SSE_KMS_KEY_ID`: The AWS KMS key ID to use for encryption. **Required** when `EXTERNAL_S3_SSE_TYPE` is set to `SSE-KMS`.
- `EXTERNAL_S3_SSE_KMS_ENCRYPTION_CONTEXT`: An optional JSON object representing the KMS encryption context. **Only used with `SSE-KMS`**. If set, it must be a valid JSON object.

!!! info

    AWS S3 already [encrypts new objects by default :fontawesome-solid-external-link:{.external-link-icon}](https://aws.amazon.com/blogs/aws/amazon-s3-encrypts-new-objects-by-default/){:target="_blank"}. Other providers may not.

### SSE-S3 Example

To use SSE-S3 (AES256 encryption managed by S3):

```bash
ov stack config set EXTERNAL_S3_SSE_TYPE=SSE-S3 EXTERNAL_S3_SSE_KMS_KEY_ID= EXTERNAL_S3_SSE_KMS_ENCRYPTION_CONTEXT=
```

### SSE-KMS Example

To use SSE-KMS with a specific AWS KMS key and an optional encryption context:

```bash
ov stack config set \
  EXTERNAL_S3_SSE_TYPE=SSE-KMS \
  EXTERNAL_S3_SSE_KMS_KEY_ID=arn:aws:kms:eu-west-1:123456789012:key/12345678-1234-1234-1234-123456789012 \
  EXTERNAL_S3_SSE_KMS_ENCRYPTION_CONTEXT='{"department":"engineering","project":"openvidu"}'
```

## Troubleshooting

On any problem, check these sections:

- [Config Troubleshooting](../configuration/changing-config.md#troubleshooting-configuration)
- [Status and health checks](../operations.md#status)
