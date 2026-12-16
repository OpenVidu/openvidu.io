---
title: "OpenVidu Single Node with the OpenVidu CLI"
description: "Every OpenVidu service on one server. Deploy and administer OpenVidu Single Node with the OpenVidu CLI, on-premises or on five clouds."
---

# OpenVidu Single Node

--8<-- "self-hosting-cli/common/cli-chip.md"

OpenVidu Single Node is a production-ready deployment option that provides all the necessary features for running real-time applications with medium user load. It is available in two editions:

- **COMMUNITY**{ .openvidu-tag .openvidu-community-tag }: the open-source edition, free to use.
- **PRO**{ .openvidu-tag .openvidu-pro-tag }: adds [**2x performance**](../../self-hosting/production-ready/performance.md) and [**advanced observability**](../../self-hosting/production-ready/observability/index.md) on top of everything COMMUNITY offers. [Create an OpenVidu account :fontawesome-solid-external-link:{.external-link-icon}](../../../account.md){:target="_blank"} to get a 15-day free trial license key.

!!! info

    Scalability and fault tolerance require a multi-node setup. If you need them, consider using [OpenVidu Elastic](../elastic/index.md) or [OpenVidu High Availability](../ha/index.md).

OpenVidu Single Node is deployed and operated with the [OpenVidu CLI](../install-cli.md) (`ov`), on your own servers or on any of these clouds: one command creates it, and the same commands check it, change it, update it and take it down. See [How OpenVidu is deployed](../index.md#how-openvidu-is-deployed).

Choose your provider:

<div class="provider-buttons" markdown>

[:material-server:{.icon .lg-icon .provider-icon} **On-premises**](on-premises/install.md){ .md-button .md-button--primary .provider-link }

[:material-aws:{.icon .lg-icon .provider-icon} **AWS**](aws/install.md){ .md-button .md-button--primary .provider-link }

[:material-microsoft-azure:{.icon .lg-icon .provider-icon} **Azure**](azure/install.md){ .md-button .md-button--primary .provider-link }

[:material-google-cloud:{.icon .lg-icon .provider-icon} **GCP**](gcp/install.md){ .md-button .md-button--primary .provider-link }

[:material-digital-ocean:{.icon .lg-icon .provider-icon} **DigitalOcean**](digitalocean/install.md){ .md-button .md-button--primary .provider-link }

[:custom-oracle-cloud-infrastructure:{.icon .lg-icon .provider-icon} **OCI**](oracle/install.md){ .md-button .md-button--primary .provider-link }

</div>
