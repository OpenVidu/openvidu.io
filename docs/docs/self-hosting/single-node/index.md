---
title: "OpenVidu Single Node"
description: "Every OpenVidu service on one server. Install, upgrade and administer Single Node on-premises or on AWS, Azure, Google Cloud, Oracle or DigitalOcean."
---

# OpenVidu Single Node

!!! tip "Try the OpenVidu CLI"

    You can also deploy OpenVidu Single Node with the [OpenVidu CLI](../../self-hosting-cli/single-node/index.md) **BETA**{ .openvidu-tag .openvidu-beta-tag }, one tool (`ov`) that deploys and operates OpenVidu with the same commands everywhere. It is where self-hosting OpenVidu is heading; while it is in beta, Scripts remain the recommended option for production.

OpenVidu Single Node is a production-ready deployment option that provides all the necessary features for running real-time applications with medium user load. It is available in two editions:

- **COMMUNITY**{ .openvidu-tag .openvidu-community-tag }: the open-source edition, free to use.
- **PRO**{ .openvidu-tag .openvidu-pro-tag }: adds [**2x performance**](../production-ready/performance.md) and [**advanced observability**](../production-ready/observability/index.md) on top of everything COMMUNITY offers. [Create an OpenVidu account :fontawesome-solid-external-link:{.external-link-icon}](../../../account.md){:target="_blank"} to get a 15-day free trial license key.

!!! info

    Scalability and fault tolerance require a multi-node setup. If you need them, consider using [OpenVidu Elastic](../elastic/index.md) or [OpenVidu High Availability](../ha/index.md).

Choose your provider:

<div class="provider-buttons" markdown>

[:material-server:{.icon .lg-icon .provider-icon} **On-premises**](./on-premises/install.md){ .md-button .md-button--primary .provider-link }

[:material-aws:{.icon .lg-icon .provider-icon} **AWS**](./aws/install.md){ .md-button .md-button--primary .provider-link }

[:material-microsoft-azure:{.icon .lg-icon .provider-icon} **Azure**](./azure/install.md){ .md-button .md-button--primary .provider-link }

[:material-google-cloud:{.icon .lg-icon .provider-icon} **GCP**](./gcp/install.md){ .md-button .md-button--primary .provider-link }

[:material-digital-ocean:{.icon .lg-icon .provider-icon} **DigitalOcean**](./digitalocean/install.md){ .md-button .md-button--primary .provider-link }

[:custom-oracle-cloud-infrastructure:{.icon .lg-icon .provider-icon} **OCI**](./oracle/install.md){ .md-button .md-button--primary .provider-link }

</div>
