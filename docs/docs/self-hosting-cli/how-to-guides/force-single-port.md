---
title: "Force media through port 443 with the OpenVidu CLI"
description: "Send all the media of a stack deployed with the OpenVidu CLI through port 443 with TURN, for networks that block every other port."
---

# Force media traffic through port 443

--8<-- "self-hosting-cli/common/cli-chip.md"

OpenVidu uses a range of ports for WebRTC media. This guide sends all of it through port 443 instead, over UDP or TLS.

## 443 UDP

Close the ports of direct WebRTC, and all the media goes through the TURN server on port 443 UDP. These are the rules:

=== "Single Node"

    **Inbound port rules**:

    | Protocol | <div class="w-8em">Ports</div> | <div class="w-8em">Source</div> | Description |
    | -------- | ----- | ------ | ----------- |
    | TCP | 80 | 0.0.0.0/0, ::/0 | Redirect HTTP traffic to HTTPS and Let's Encrypt validation. |
    | TCP | 443 | 0.0.0.0/0, ::/0 | Allows access to the following: <ul><li>LiveKit API.</li><li>OpenVidu Dashboard.</li><li>OpenVidu Meet.</li><li>WHIP API.</li><li>TURN with TLS.</li><li>Custom layouts</li></ul> |
    | UDP | 443 | 0.0.0.0/0, ::/0 | TURN server over UDP. |
    | TCP | 1935 | 0.0.0.0/0, ::/0 | (Optional) Needed if you want to ingest RTMP streams using Ingress service. |
    | TCP | 9000 | 0.0.0.0/0, ::/0 | (Optional) Needed if you want to expose MinIO publicly. |
    | UDP | 50000-60000 | Own Node | Open only these ports internally so the node itself via its own private IP can reach itself. Needed for TURN to relay media to the Media Servers. |

    Keep the admin ports open too: `22/tcp` and, on **PRO**{ .openvidu-tag .openvidu-pro-tag }, `6443/tcp`.

    **Outbound port rules**:

    Allow all outbound traffic or, at least:

    - Internet access, to download images and, on PRO, to validate the license at `accounts.openvidu.io`.
    - The private IP of the node itself.

=== "Elastic"

    === "Master Node"

        **Inbound port rules**:

        | Protocol | <div class="w-8em">Ports</div> | <div class="w-8em">Source</div> | Description |
        | -------- | ----- | ------ | ----------- |
        | TCP | 80 | 0.0.0.0/0, ::/0 | Redirect HTTP traffic to HTTPS and Let's Encrypt validation. |
        | TCP | 443 | 0.0.0.0/0, ::/0 | Allows access to the following: <ul><li>LiveKit API.</li><li>OpenVidu v2 Compatibility API</li><li>OpenVidu Dashboard.</li><li>OpenVidu Meet.</li><li>WHIP API.</li><li>TURN with TLS.</li><li>Custom layouts</li></ul> |
        | TCP | 1935 | 0.0.0.0/0, ::/0 | (Optional) Needed if you want to ingest RTMP streams using Ingress service. |
        | TCP | 9000 | 0.0.0.0/0, ::/0 | (Optional) Needed if you want to expose MinIO publicly. |

        Keep the admin and internal ports of the [installation guide](../elastic/on-premises/install.md#port-rules) open too.

        **Outbound port rules**:

        Allow all outbound traffic or, at least:

        - Internet access, to download images and, on PRO, to validate the license at `accounts.openvidu.io`.
        - The private IPs of the Media Nodes.


    === "Media Node"

        **Inbound port rules**:

        | Protocol | <div class="w-8em">Ports</div> | <div class="w-8em">Source</div> | Description |
        | -------- | ----- | ------ | ----------- |
        | UDP | 443 | 0.0.0.0/0, ::/0 | STUN/TURN over UDP. |
        | UDP | 50000-60000 | Media Nodes | Open only these ports internally. Needed for TURN to relay media to the Media Servers. |

        Keep the admin and internal ports of the [installation guide](../elastic/on-premises/install.md#port-rules) open too.

        **Outbound port rules**:

        Allow all outbound traffic or, at least:

        - Internet access, to download images and, on PRO, to validate the license at `accounts.openvidu.io`.
        - The private IPs of the Master Nodes.
        - The private IPs of the Media Nodes.

=== "High Availability"

    === "Master Node"

        **Inbound port rules**:

        | Protocol | <div class="w-8em">Ports</div> | <div class="w-15em">Source</div> | Description |
        | -------- | ----- | ------ | ----------- |
        | TCP | 1935 | Load Balancer | Needed for RTMP Ingress service. The load balancer terminates RTMPS and sends plain RTMP to Caddy on the masters, which forwards it to Ingress. |
        | TCP | 5349 | Load Balancer | Needed for TURN with TLS. Master Nodes need access to this port to reach TURN service and expose it using TLS (TURNS). |
        | TCP | 7880 | Load Balancer | Allows access to the following to the Load Balancer: <ul><li>LiveKit API.</li><li>OpenVidu v2 Compatibility API</li><li>OpenVidu Dashboard.</li><li>OpenVidu Meet.</li><li>WHIP API.</li><li>Custom layouts</li></ul> |

        Keep the admin and internal ports of the [installation guide](../ha/on-premises/install.md#port-rules) open too.

        **Outbound port rules**:

        Allow all outbound traffic or, at least:

        - Internet access, to download images and, on PRO, to validate the license at `accounts.openvidu.io`.
        - The private IPs of the Master Nodes.
        - The private IPs of the Media Nodes.

    === "Media Node"

        **Inbound port rules**:

        | Protocol | <div class="w-8em">Ports</div> | <div class="w-8em">Source</div> | Description |
        | -------- | ----- | ------ | ----------- |
        | UDP | 443 | 0.0.0.0/0, ::/0 | STUN/TURN over UDP. |
        | UDP | 50000-60000 | Media Nodes | Open only these ports internally. Needed for TURN to relay media to the Media Servers. |

        Keep the admin and internal ports of the [installation guide](../ha/on-premises/install.md#port-rules) open too.

        **Outbound port rules**:

        Allow all outbound traffic or, at least:

        - Internet access, to download images and, on PRO, to validate the license at `accounts.openvidu.io`.
        - The private IPs of the Master Nodes.
        - The private IPs of the Media Nodes.

## 443 TLS

Users whose network only allows TLS on port 443 can already connect: OpenVidu supports TURN with TLS by default. Follow this section only to send **all** the traffic that way. These are the rules:

=== "Single Node"

    **Inbound port rules**:

    | Protocol | Ports | <div class="w-8em">Source</div> | Description |
    | -------- | ----- | ------ | ----------- |
    | TCP | 80 | 0.0.0.0/0, ::/0 | Redirect HTTP traffic to HTTPS and Let's Encrypt validation. |
    | TCP | 443 | 0.0.0.0/0, ::/0 | Allows access to the following: <ul><li>LiveKit API.</li><li>OpenVidu Dashboard.</li><li>OpenVidu Meet.</li><li>WHIP API.</li><li>TURN with TLS.</li><li>Custom layouts</li></ul> |
    | TCP | 1935 | 0.0.0.0/0, ::/0 | (Optional) Needed if you want to ingest RTMP streams using Ingress service. |
    | TCP | 9000 | 0.0.0.0/0, ::/0 | (Optional) Needed if you want to expose MinIO publicly. |
    | UDP | 50000-60000 | Own Node | Open only these ports internally so the node itself via its own private IP can reach itself. Needed for TURN to relay media to the Media Servers. |

    Keep the admin ports open too: `22/tcp` and, on **PRO**{ .openvidu-tag .openvidu-pro-tag }, `6443/tcp`.

    **Outbound port rules**:

    Allow all outbound traffic or, at least:

    - Internet access, to download images and, on PRO, to validate the license at `accounts.openvidu.io`.
    - The private IP of the node itself.

=== "Elastic"

    === "Master Node"

        **Inbound port rules**:

        | Protocol | Ports | <div class="w-8em">Source</div> | Description |
        | -------- | ----- | ------ | ----------- |
        | TCP | 80 | 0.0.0.0/0, ::/0 | Redirect HTTP traffic to HTTPS and Let's Encrypt validation. |
        | TCP | 443 | 0.0.0.0/0, ::/0 | Allows access to the following: <ul><li>LiveKit API.</li><li>OpenVidu v2 Compatibility API</li><li>OpenVidu Dashboard.</li><li>OpenVidu Meet.</li><li>WHIP API.</li><li>TURN with TLS.</li><li>Custom layouts</li></ul> |
        | TCP | 1935 | 0.0.0.0/0, ::/0 | (Optional) Needed if you want to ingest RTMP streams using Ingress service. |
        | TCP | 9000 | 0.0.0.0/0, ::/0 | (Optional) Needed if you want to expose MinIO publicly. |

        Keep the admin and internal ports of the [installation guide](../elastic/on-premises/install.md#port-rules) open too.

        **Outbound port rules**:

        Allow all outbound traffic or, at least:

        - Internet access, to download images and, on PRO, to validate the license at `accounts.openvidu.io`.
        - The private IPs of the Media Nodes.

    === "Media Node"

        **Inbound port rules**:

        | Protocol | <div class="w-8em">Ports</div> | <div class="w-8em">Source</div> | Description |
        | -------- | ----- | ------ | ----------- |
        | UDP | 50000-60000 | Media Nodes | Open only these ports internally. Needed for TURN to relay media to the Media Servers. |

        Keep the admin and internal ports of the [installation guide](../elastic/on-premises/install.md#port-rules) open too.

        **Outbound port rules**:

        Allow all outbound traffic or, at least:

        - Internet access, to download images and, on PRO, to validate the license at `accounts.openvidu.io`.
        - The private IP of the Master Node.
        - The private IPs of the Media Nodes.

=== "High Availability"

    === "Master Node"

        **Inbound port rules**:

        | Protocol | <div class="w-8em">Ports</div> | <div class="w-15em">Source</div> | Description |
        | -------- | ----- | ------ | ----------- |
        | TCP | 1935 | Load Balancer | Needed for RTMP Ingress service. The load balancer terminates RTMPS and sends plain RTMP to Caddy on the masters, which forwards it to Ingress. |
        | TCP | 5349 | Load Balancer | Needed for TURN with TLS. Master Nodes need access to this port to reach TURN service and expose it using TLS (TURNS). |
        | TCP | 7880 | Load Balancer | Allows access to the following to the Load Balancer: <ul><li>LiveKit API.</li><li>OpenVidu v2 Compatibility API</li><li>OpenVidu Dashboard.</li><li>OpenVidu Meet.</li><li>WHIP API.</li><li>Custom layouts</li></ul> |

        Keep the admin and internal ports of the [installation guide](../ha/on-premises/install.md#port-rules) open too.

        **Outbound port rules**:

        Allow all outbound traffic or, at least:

        - Internet access, to download images and, on PRO, to validate the license at `accounts.openvidu.io`.
        - The private IPs of the Master Nodes.
        - The private IPs of the Media Nodes.

    === "Media Node"

        **Inbound port rules**:

        | Protocol | <div class="w-8em">Ports</div> | <div class="w-8em">Source</div> | Description |
        | -------- | ----- | ------ | ----------- |
        | UDP | 50000-60000 | Media Nodes | Open only these ports internally. Needed for TURN to relay media to the Media Servers. |

        Keep the admin and internal ports of the [installation guide](../ha/on-premises/install.md#port-rules) open too.

        **Outbound port rules**:

        Allow all outbound traffic or, at least:

        - Internet access, to download images and, on PRO, to validate the license at `accounts.openvidu.io`.
        - The private IPs of the Master Nodes.
        - The private IPs of the Media Nodes.

## Restart required

!!! info
    On a new installation, change the ports before deploying and you do not need to restart.

After closing the ports, restart the stack:

```bash
ov stack restart
```

## How it works

The client connects to the [TURN :fontawesome-solid-external-link:{.external-link-icon}](https://en.wikipedia.org/wiki/Traversal_Using_Relays_around_NAT){:target="_blank"} server on port 443, which forwards the media to the Media Server inside the internal network. That is why UDP `50000-60000` must be open between the nodes (or to the node itself, on a Single Node).

The TURN server only forwards media to the nodes and ports of OpenVidu. See [TURN server security](turn-security.md).

## Troubleshooting: media not flowing

### 1. Verify internal port rules

These UDP ports must be open between the Media Nodes (or to the node itself, on a Single Node):

- **Outgoing**: 40000-50000, from the TURN server.
- **Incoming**: 50000-60000, to the Media Server.

### 2. Verify the relay IP

OpenVidu detects which private IP of the node to use. See which one it chose in the logs:

```bash
ov stack logs livekit-server 2>&1 | grep "TURN relay address"
```

You should see a log entry like:

```
INFO    openvidu    service/turn.go:204    Using first local IP as TURN relay address    {"relayAddress": "192.168.1.10", "preferredInterface": ""}
```

If it is not the IP the other nodes use, which can happen with several network interfaces, the media does not arrive.

Choose the interface in `livekit.yaml`:

```bash
ov stack config file edit livekit.yaml
```

Set the interface under the `turn:` section:

```yaml
turn:
  # ... other properties ...
  relay_preferred_interface: <interface-name>
```

`<interface-name>` is the interface used between the nodes, such as `eth0` or `ens5`.

## Considerations

- The media is always encrypted, over UDP too.
- **443 UDP** adds some latency and CPU usage, because the media is processed twice.
- **443 TLS** costs much more quality and CPU. On Elastic and High Availability all the media also goes through the Master Nodes, which can become a bottleneck. Use it only if you have no other option.
