---
title: "TURN server security with the OpenVidu CLI"
description: "How the embedded TURN server limits the peers it relays to, and how to change those limits in a stack deployed with the OpenVidu CLI."
---

# TURN server security

--8<-- "self-hosting-cli/common/cli-chip.md"

OpenVidu includes a [TURN :fontawesome-solid-external-link:{.external-link-icon}](https://en.wikipedia.org/wiki/Traversal_Using_Relays_around_NAT){:target="_blank"} server, which forwards media for users whose network blocks direct WebRTC. It is protected by default so that nobody can use it to reach other machines. **You normally do not need to change anything.**

This guide explains those protections and how to adjust them.

## Why the relay needs protecting

When it starts, each node checks if it is **publicly reachable** on the media ports:

- With a 1-to-1 NAT public IP, it is.
- If the IP it announces is one of its local interfaces, it is **not**.
- Otherwise, it sends a UDP packet to its own public IP. If the packet does not come back, it is **not**.

If it is not, the node announces its **private IP** for TURN and sends the media through port `443`. OpenVidu then works behind a NAT or a proxy with no configuration, but the server gives out an internal address, so it needs the protections below.

!!! info
    See which address a node chose in the logs:

    ```bash
    ov stack logs livekit-server 2>&1 | grep "TURN relay address"
    # INFO  openvidu  service/turn.go  Using first local IP as TURN relay address  {"relayAddress": "192.168.1.10", ...}
    ```

## Default security mechanisms

They are active on every deployment.

### Peer IP allowlist

It only forwards traffic to:

- The local IPs of the **node itself**.
- The **nodes of the stack**. New ones are added automatically.

Any other address is rejected, such as a public machine or the metadata service of the cloud.

### Relay port restriction

It only forwards packets to the media ports: `rtc.port_range_start` to `rtc.port_range_end` (`50000` to `60000` by default) or, with no range, `rtc.udp_port` (and `3478` with `rtc.use_stun_port_as_ice`).

### TCP relay disabled (RFC 6062)

[RFC 6062 :fontawesome-solid-external-link:{.external-link-icon}](https://datatracker.ietf.org/doc/html/rfc6062){:target="_blank"} lets a client reach other machines over TCP. It is **disabled**, because WebRTC only needs UDP. If you turn it on with [`enable_rfc6062`](#configuration-values), the two restrictions above also apply to it.

### Time-limited, per-participant credentials

Each participant gets their own credentials, valid for `turn.ttl_seconds` (300 seconds by default).

## Configuration values

The settings are in the `turn:` section of `livekit.yaml`. Changes are applied when you save:

```bash
ov stack config file edit livekit.yaml
```

```yaml
turn:
    # ... other properties ...

    # Enable RFC 6062 (TURN TCP allocations). Disabled by default; clients can
    # only allocate UDP relays unless this is set to true.
    enable_rfc6062: false

    # Peer CIDRs explicitly allowed to be relayed to. Any peer IP in one of these
    # CIDRs is permitted, regardless of whether it is private, public or a cluster
    # node. In addition, when this list is non-empty, restricted peer IPs
    # (private, loopback, link-local, multicast, unspecified, carrier-grade NAT,
    # NAT64 and other special-purpose ranges) that are NOT listed here are
    # denied. Empty by default.
    allow_restricted_peer_cidrs:
        - 10.0.0.0/8

    # Peer CIDRs to deny. Applies to all peer IPs and takes precedence over
    # everything else (allow list, local IPs and cluster nodes). Empty by default.
    deny_peer_cidrs:
        - 169.254.0.0/16

    # Explicitly set the relay IP advertised by TURN (skips auto-discovery).
    # relay_address: 10.0.0.1

    # Network interface to take the relay address from during auto-discovery on
    # nodes that are not publicly reachable. Ignored when relay_address is set or
    # the node is publicly reachable.
    # relay_preferred_interface: eth0
```

<div class="nowrap-first-column" markdown>

| Property | Type | Default | Description |
| -------- | ---- | ------- | ----------- |
| `enable_rfc6062` | boolean | `false` | Allow TURN TCP allocations (RFC 6062). Keep disabled unless you specifically need TCP relays. |
| `allow_restricted_peer_cidrs` | list | _empty_ | CIDRs whose peer IPs are explicitly allowed to be relayed to. When non-empty, also denies restricted peer IPs not listed. |
| `deny_peer_cidrs` | list | _empty_ | CIDRs whose peer IPs are denied. Takes precedence over the allow list, local IPs and cluster nodes. |
| `relay_address` | string | _auto_ | Force the relay IP. Overrides auto-discovery. |
| `relay_preferred_interface` | string | _auto_ | Interface to source the relay IP from when the node is not publicly reachable. |

</div>

### How the relay permission decision is made

For each address, the first rule that matches decides:

1. The IP matches `deny_peer_cidrs` → **denied**.
2. The IP matches `allow_restricted_peer_cidrs` → **allowed**.
3. An allow list is configured **and** the IP is restricted (see below) and not listed → **denied**.
4. The IP is one of the node's local interface IPs or a registered cluster node → **allowed**.
5. Otherwise → **denied**.

**Restricted** IPs are the addresses that are not publicly routable: private (`10.0.0.0/8`, `172.16.0.0/12`, `192.168.0.0/16`, `fc00::/7`), loopback, link-local, multicast and unspecified addresses, plus `0.0.0.0/8`, carrier-grade NAT (`100.64.0.0/10`), benchmarking (`198.18.0.0/15`), reserved (`240.0.0.0/4`, broadcast included) and NAT64 (`64:ff9b::/96`, `64:ff9b:1::/48`).

The port and TCP restrictions always apply.

!!! danger "Don't lock out your own nodes"
    If you set `allow_restricted_peer_cidrs` without the private networks of your nodes, or `deny_peer_cidrs` with them, **the media stops working**.

## Example configurations

Add these to the `turn:` section of `livekit.yaml`, [as above](#configuration-values).

### Block the cloud metadata endpoint

It is already blocked by default. This keeps it blocked even if you allow more addresses later:

```yaml
turn:
    deny_peer_cidrs:
        - 169.254.0.0/16   # link-local — includes 169.254.169.254 (cloud metadata)
```

It is safe on every deployment.

### Forbid relaying to all private networks

If **every node is publicly reachable**, you can also deny every private network:

```yaml
turn:
    deny_peer_cidrs:
        - 10.0.0.0/8       # RFC 1918 private
        - 172.16.0.0/12    # RFC 1918 private
        - 192.168.0.0/16   # RFC 1918 private
        - 100.64.0.0/10    # carrier-grade NAT (RFC 6598)
        - 169.254.0.0/16   # link-local (incl. cloud metadata)
        - 127.0.0.0/8      # loopback
        # IPv6 equivalents (harmless to keep on IPv4-only deployments):
        - fc00::/7         # unique local
        - fe80::/10        # link-local
        - ::1/128          # loopback
```

!!! danger "Only for fully public deployments"
    If any node is *not* publicly reachable, **this blocks your own media**. Check first that every node chose a **public** address:

    ```bash
    ov stack logs livekit-server 2>&1 | grep "TURN relay address"
    ```
    If you see a private IP (`192.168.x.x`, `10.x.x.x`, `172.x.x.x`), do **not** use it.

### Allow only specific peer ranges

`allow_restricted_peer_cidrs` allows the networks you list and denies every other [restricted address](#how-the-relay-permission-decision-is-made). Public addresses are not affected.

List **every internal network OpenVidu uses**, or you block your own media: the one of your nodes, and those of their local interfaces, such as Docker (often `172.17.0.0/16`) or a VPN:

```yaml
turn:
    allow_restricted_peer_cidrs:
        - 10.10.0.0/16     # cluster nodes / Media Servers subnet
        - 172.17.0.0/16    # Docker bridge (local interface) — required in Docker deployments
```

!!! tip "Combine allow and deny"
    `deny_peer_cidrs` always wins, so you can allow a wide network and deny a part of it:

    ```yaml
    turn:
        allow_restricted_peer_cidrs:
            - 10.0.0.0/8       # allow the whole private range...
        deny_peer_cidrs:
            - 10.99.0.0/16     # ...except this sensitive subnet
            - 169.254.0.0/16   # ...and never the metadata endpoint
    ```
### Set a specific relay address

A node that is **not** publicly reachable announces the **first local IP** it finds. With several interfaces (Docker, a VPN, a second network card) it can be the wrong one. There are two ways to choose it.

**The address itself**, with `relay_address`:

```yaml
turn:
    relay_address: 192.168.1.50
```

**The interface**, with `relay_preferred_interface`, if its IP can change:

```yaml
turn:
    relay_preferred_interface: eth1
```

- The address must be one of the node itself, reachable on the media ports.
- You do **not** need to add it to `allow_restricted_peer_cidrs`.
- `relay_preferred_interface` is ignored if `relay_address` is set or the node is publicly reachable.
- Check the address the node chose:

  ```bash
  ov stack logs livekit-server 2>&1 | grep "TURN relay address"
  ```

## Related guides

- [Force media traffic through port 443](force-single-port.md)
- [Deploy and configure with an external proxy](deploy-with-external-proxy.md)
- [TURN security best practices :fontawesome-solid-external-link:{.external-link-icon}](https://www.enablesecurity.com/blog/turn-security-best-practices/){:target="_blank"}