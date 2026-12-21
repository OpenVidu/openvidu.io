---
title: "OpenVidu High Availability with the OpenVidu CLI"
description: "Four Master Nodes and Media Nodes that scale. Deploy and administer OpenVidu High Availability with the OpenVidu CLI, on-premises or on five clouds."
---

# OpenVidu High Availability

--8<-- "self-hosting-cli/common/cli-chip.md"

OpenVidu High Availability is part of the **PRO**{ .openvidu-tag .openvidu-pro-tag } edition of OpenVidu. It runs four Master Nodes and as many Media Nodes as your load needs, and keeps working if any one of the masters fails. The Media Nodes carry the rooms: on a cloud they autoscale, and on your own servers you add and remove them while the stack runs. Not sure which type you need? [Compare the deployment types](../../self-hosting/deployment-types.md).

With the [OpenVidu CLI](../install-cli.md) (`ov`), one command deploys OpenVidu High Availability on your own servers or on five clouds, and the same tool operates it afterwards: it checks the stack, changes its configuration, turns its modules on and off, updates it and takes it down. A new stack runs Egress, the Dashboard, OpenVidu Meet and observability; Ingress is off until you add it.

To deploy it:

1. [Install the OpenVidu CLI](../install-cli.md#install-the-openvidu-cli) on your machine.
2. Follow the guide of your provider, below: one command deploys the stack.
3. [Operate the stack](../operations.md) from its directory.

Choose your provider:

<div class="provider-buttons" markdown>

[:material-server:{.icon .lg-icon .provider-icon} **On-premises**](on-premises/install.md){ .md-button .md-button--primary .provider-link }

[:material-aws:{.icon .lg-icon .provider-icon} **AWS**](aws/install.md){ .md-button .md-button--primary .provider-link }

[:material-microsoft-azure:{.icon .lg-icon .provider-icon} **Azure**](azure/install.md){ .md-button .md-button--primary .provider-link }

[:material-google-cloud:{.icon .lg-icon .provider-icon} **GCP**](gcp/install.md){ .md-button .md-button--primary .provider-link }

[:material-digital-ocean:{.icon .lg-icon .provider-icon} **DigitalOcean**](digitalocean/install.md){ .md-button .md-button--primary .provider-link }

[:custom-oracle-cloud-infrastructure:{.icon .lg-icon .provider-icon} **OCI**](oracle/install.md){ .md-button .md-button--primary .provider-link }

</div>
