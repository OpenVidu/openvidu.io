Go into the stack's directory, which the deploy created:

```bash
cd my-stack
```

### Check the stack

`ov stack status` shows the state of every service and node, and `ov stack test` checks that OpenVidu works:

```bash
ov stack status
ov stack test
```

### Read the logs

This follows the logs of one service, by the name `ov stack status` shows:

```bash
ov stack logs livekit-server -f
```

Without a service, `ov stack logs` shows the logs of every service.

### Modules

The stack starts with the modules `egress`, `dashboard`, `meet` and `observability`. `ingress` (RTMP and WHIP input) is off, and so is `v2compatibility` on **PRO**{ .openvidu-tag .openvidu-pro-tag }. These commands list the modules, turn `ingress` on and turn `observability` off, while the stack runs:

```bash
ov stack module ls
ov stack module add ingress
ov stack module rm observability
```

Only the services the change affects restart. See [Enable and disable modules](/docs/self-hosting-cli/how-to-guides/enable-disable-modules.md).
