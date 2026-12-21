---
title: "Create an AWS certificate for HA with the OpenVidu CLI"
description: "Create the AWS Certificate Manager certificate and the DNS records that a High Availability stack of the OpenVidu CLI uses for its domain."
---

# Create AWS certificate for OpenVidu HA deployment

--8<-- "self-hosting-cli/common/cli-chip.md"

High Availability on AWS needs a certificate of AWS Certificate Manager (ACM) for its load balancer.

!!! info "When your domain is in Route 53, you do not need this guide"

    If it is in the same account, the deploy creates the certificate and the DNS records. See [High Availability on AWS](../ha/aws/install.md).

Follow this guide if the DNS of your domain is **outside Route 53**, in another account, or you manage it yourself with `--param HostedZoneId=`.

## Prerequisites

You need a domain, access to its DNS and access to Certificate Manager in your AWS account.

## Creation

=== "AWS Certificate creation"

    In AWS Certificate Manager, request a public certificate for your domain:

    ![AWS Certificate Manager view](../../../assets/images/platform/self-hosting/how-to-guides/create-configure-cert/domain-name-for-certificate.png){ .round-corners loading=lazy }

    /// caption
    Domain configuration
    ///

    Replace **`yourdesiredname`** with the name you want and **`yourdomain`** with your domain.

    Leave the rest as it is and click **Request**.



The certificate is pending until you prove that the domain is yours, with a DNS record:

=== "Create record in your domain provider"

    Create a CNAME record with the **CNAME name** (without your domain) and the **CNAME value** shown on the page of the certificate.

=== "Create record in Route 53"

    ![Create record in Route 53](../../../assets/images/platform/self-hosting/how-to-guides/create-configure-cert/create-record-route53.png){ .round-corners loading=lazy }

    Click **Create records in Route 53** and then **Create records**.

    ![Create record page](../../../assets/images/platform/self-hosting/how-to-guides/create-configure-cert/create-record-page.png){ .round-corners loading=lazy }
    /// caption
    Create record for certificate
    ///

    Wait until the status is **Issued**.

## Deploy the HA stack with the certificate

Copy the **ARN** of the certificate and deploy with it:

```bash
ov stack deploy my-stack --cloud aws --aws-region <region> \
  --edition pro --openvidu-pro-license <your-license> \
  --deployment-type ha \
  --domain-name yourdesiredname.yourdomain \
  --param OpenViduCertificateARN=arn:aws:acm:<region>:<account>:certificate/<id> \
  --mode auto
```

For the other options, see [High Availability on AWS](../ha/aws/install.md).

## Point the domain at the load balancer

Create the record as soon as the deploy prints it. Until then OpenVidu is not reachable. `NLBDNS` is the name of the load balancer:

- **Outside Route 53**: a **CNAME** from your domain to `NLBDNS`.
- **In Route 53**: an **alias**, as follows.

![Create Load Balancer record](../../../assets/images/platform/self-hosting/how-to-guides/create-configure-cert/create-lbrecord.png){ .round-corners loading=lazy }

- Enable **Alias**.
- In **subdomain**, enter `yourdesiredname`.
- In **Choose endpoint**, select *Alias to Network Load Balancer* and the region of the stack.
- Select the load balancer whose name is `NLBDNS`.
