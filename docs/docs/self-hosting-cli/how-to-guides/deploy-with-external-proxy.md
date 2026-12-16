---
title: "Deploy behind an external proxy with the OpenVidu CLI"
description: "Put a stack deployed with the OpenVidu CLI behind your own reverse proxy or load balancer, with the settings and the proxy configuration it needs."
---

# How to deploy and configure OpenVidu with an existing external proxy

--8<-- "self-hosting-cli/common/cli-chip.md"

OpenVidu includes a [Caddy server :fontawesome-solid-external-link:{.external-link-icon}](https://caddyserver.com/){:target="_blank"} that manages the certificates. Follow this guide only if you want to put your own proxy in front, for example because you already have one. Otherwise, see the [installation guides](../index.md#choose-your-deployment).

- [External Proxy for OpenVidu Single Node](#single-node)
- [External Proxy for OpenVidu Elastic](#elastic)
- [External Proxy for OpenVidu High Availability](#high-availability)

=== "Single Node"

    !!! note
        Read the [Single Node installation](../single-node/on-premises/install.md) first. This guide only explains what changes.

    ![OpenVidu Single Node On Premises Architecture with External Proxy](../../../assets/images/platform/self-hosting/how-to-guides/external-proxy/single-node-external-proxy-light.svg#only-light){ .round-corners loading=lazy }
    ![OpenVidu Single Node On Premises Architecture with External Proxy](../../../assets/images/platform/self-hosting/how-to-guides/external-proxy/single-node-external-proxy-dark.svg#only-dark){ .round-corners loading=lazy }

    **1. Prerequisites**

    In addition to the [requirements of a Single Node](../single-node/on-premises/install.md#requirements):

    - A proxy server, better on its own machine. On the same machine as OpenVidu, it can only use the ports 80, 443 and 1935.
    - Users must be able to reach both the proxy and OpenVidu.
    - A domain for OpenVidu and another one for TURN, both pointing at the **proxy**. Here they are `openvidu.example.io` and `turn.example.io`.
    **2. Port Rules**

    Open these ports instead of those of the [Single Node installation](../single-node/on-premises/install.md#port-rules):

    === "OpenVidu Machine"

        **Inbound Rules**

        | Protocol    | Ports          | <div class="w-8em">Source</div>          | Description                                                |
        | ----------- | -------------- | --------------- | ---------------------------------------------------------- |
        | TCP         | 7880           | External proxy | Allows access to the following: <ul><li>LiveKit API.</li><li>OpenVidu Dashboard.</li><li>OpenVidu Meet.</li><li>WHIP API.</li><li>Custom layouts</li></ul> |
        | TCP         | 5349           | External proxy | TURN with TLS. |
        | TCP         | 1945 (COMMUNITY) or 1935 (PRO) | External proxy | Needed if you want to ingest RTMP streams using Ingress service. On COMMUNITY the proxy reaches Ingress directly on `1945`; on PRO, Caddy still receives plain RTMP on `1935`. |
        | UDP         | 443            | 0.0.0.0/0, ::/0 | STUN/TURN server over UDP. |
        | TCP         | 9000           | 0.0.0.0/0, ::/0 | Needed if you want to expose MinIO publicly. |
        | TCP         | 7881           | 0.0.0.0/0, ::/0 | (Optional) Needed for WebRTC media traffic over TCP with Pion. |
        | UDP         | 7885           | 0.0.0.0/0, ::/0 | Needed if you want to ingest WebRTC using WHIP. |
        | UDP         | 50000-60000    | 0.0.0.0/0, ::/0 | Needed for WebRTC media traffic over UDP. |
        | TCP         | 50000-60000    | 0.0.0.0/0, ::/0 | (Optional) Needed for WebRTC media traffic over TCP with Mediasoup. Without it, clients that cannot use UDP relay their media through TURN. |

        Keep the admin ports open too: `22/tcp` and, on **PRO**{ .openvidu-tag .openvidu-pro-tag }, `6443/tcp`.

        **Outbound Rules**

        Allow all outbound traffic.

    === "Proxy Server"

        **Inbound Rules**

        | Protocol    | Ports          | <div class="w-8em">Source</div>          | Description                                                |
        | ----------- | -------------- | --------------- | ---------------------------------------------------------- |
        | TCP         | 80             | 0.0.0.0/0, ::/0 | HTTP redirection to HTTPS. |
        | TCP         | 443            | 0.0.0.0/0, ::/0 | HTTPS access to the OpenVidu API and TURN with TLS. |
        | TCP         | 1935           | 0.0.0.0/0, ::/0 | RTMP with TLS. |

    **3. Deploy OpenVidu Single Node with the `--external-proxy` flag**

    Add `--external-proxy` to the deploy, and OpenVidu serves plain HTTP to your proxy:

    === "Single Node **COMMUNITY**{ .openvidu-tag .openvidu-community-tag }"

        ```bash
        mkdir openvidu && cd openvidu
        ov stack deploy openvidu \
            --environment on-premises \
            --ssh ubuntu@<OPENVIDU_SERVER_IP> --ssh-key ~/.ssh/id_ed25519 \
            --domain-name openvidu.example.io \
            --turn-domain-name turn.example.io \
            --enabled-modules egress,ingress,dashboard,meet,observability \
            --external-proxy \
            --mode auto
        ```

    === "Single Node **PRO**{ .openvidu-tag .openvidu-pro-tag }"

        ```bash
        mkdir openvidu && cd openvidu
        ov stack deploy openvidu \
            --edition pro --environment on-premises \
            --ssh ubuntu@<OPENVIDU_SERVER_IP> --ssh-key ~/.ssh/id_ed25519 \
            --openvidu-pro-license <your-license> \
            --domain-name openvidu.example.io \
            --turn-domain-name turn.example.io \
            --enabled-modules egress,ingress,dashboard,meet,observability,v2compatibility \
            --rtc-engine mediasoup \
            --external-proxy \
            --mode auto
        ```

    Notes:

    - Replace `openvidu.example.io` and `turn.example.io` with your domains.
    - `<OPENVIDU_SERVER_IP>` is the address of the OpenVidu machine.
    - The certificate goes in your proxy, so `--certificate-type` does not apply.
    - On PRO, `--rtc-engine` can be `mediasoup` or `pion`.

    **4. Configure the external proxy**

    --8<-- "self-hosting-cli/common/proxy-nginx-advanced.md"

    Notes:

    - Replace `openvidu.example.io` and `turn.example.io` with your domains.
    - `<SINGLE_NODE_PRIVATE_IP>` is the private IP of the OpenVidu machine, or `127.0.0.1` if the proxy is on it.
    To send WebRTC through the proxy too, see [Force media traffic through port 443](force-single-port.md).

=== "Elastic"

    !!! note
        Read the [Elastic installation](../elastic/on-premises/install.md) first. This guide only explains what changes.

    ![OpenVidu Elastic On Premises Architecture with External Proxy](../../../assets/images/platform/self-hosting/how-to-guides/external-proxy/elastic-external-proxy-light.svg#only-light){ .round-corners loading=lazy }
    ![OpenVidu Elastic On Premises Architecture with External Proxy](../../../assets/images/platform/self-hosting/how-to-guides/external-proxy/elastic-external-proxy-dark.svg#only-dark){ .round-corners loading=lazy }

    **1. Prerequisites**

    In addition to the [requirements of Elastic](../elastic/on-premises/install.md#requirements):

    - A proxy server, better on its own machine. On the same machine as the Master Node, it can only use the ports 80, 443 and 1935.
    - Users must be able to reach both the proxy and the Media Nodes.
    - A domain for OpenVidu and another one for TURN, both pointing at the **proxy**. Here they are `openvidu.example.io` and `turn.example.io`.
    **2. Port Rules**

    They are those of the [Elastic installation](../elastic/on-premises/install.md#port-rules), except for the public ports of the Master Node:

    === "Master Node (to the proxy)"

        **Inbound Rules**

        | Protocol    | Ports          | <div class="w-8em">Source</div> | Description                                                |
        | ----------- | -------------- | --------------- | ---------------------------------------------------------- |
        | TCP         | 7880           | External Proxy | HTTP API: LiveKit API, OpenVidu v2 Compatibility API, Dashboard, Meet, WHIP API, custom layouts. |
        | TCP         | 5349           | External Proxy | TURN with TLS. |
        | TCP         | 1935           | External Proxy | RTMP ingest, with the `ingress` module (plain RTMP to Caddy, which forwards it to Ingress). |

        Keep its admin and internal ports open too.

    === "Media Nodes"

        They do not change.

    === "Proxy Server"

        | Protocol    | Ports          | <div class="w-8em">Source</div>          | Description                                                |
        | ----------- | -------------- | --------------- | ---------------------------------------------------------- |
        | TCP         | 80             | 0.0.0.0/0, ::/0 | HTTP redirection to HTTPS. |
        | TCP         | 443            | 0.0.0.0/0, ::/0 | HTTPS access to the OpenVidu API and TURN with TLS. |
        | TCP         | 1935           | 0.0.0.0/0, ::/0 | RTMP with TLS. |

    **3. Deploy OpenVidu Elastic with the `--external-proxy` flag**

    Deploy the master with `--external-proxy`, and then join the media nodes from the same directory:

    === "Deploy the Master Node"

        ```bash
        mkdir openvidu && cd openvidu
        ov stack deploy openvidu \
            --edition pro --environment on-premises --deployment-type elastic \
            --ssh ubuntu@<MASTER_NODE_IP> --ssh-key ~/.ssh/id_ed25519 \
            --openvidu-pro-license <your-license> \
            --domain-name openvidu.example.io \
            --turn-domain-name turn.example.io \
            --enabled-modules egress,ingress,dashboard,meet,observability,v2compatibility \
            --rtc-engine mediasoup \
            --external-proxy \
            --mode auto
        ```

        Notes:

        - Replace `openvidu.example.io` and `turn.example.io` with your domains.
        - The certificate goes in your proxy, so `--certificate-type` does not apply.
        - `--rtc-engine` can be `mediasoup` or `pion`.

    === "Join the Media Nodes"

        Once for each media node:

        ```bash
        ov stack join --ssh ubuntu@<MEDIA_NODE_IP> --as media
        ```

        See [Add a media node](../elastic/on-premises/admin.md#add-a-media-node).

    **4. Configure the external proxy**

    --8<-- "self-hosting-cli/common/proxy-nginx-advanced-elastic.md"

    Notes:

    - Replace `openvidu.example.io` and `turn.example.io` with your domains.
    - `<MASTER_NODE_PRIVATE_IP>` is the private IP of the Master Node, or `127.0.0.1` if the proxy is on it.
    To send WebRTC through the proxy too, see [Force media traffic through port 443](force-single-port.md).

=== "High Availability"

    High Availability already works with a load balancer in front: see [Expose the masters](../ha/on-premises/install.md#expose-the-masters).
