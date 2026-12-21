---
title: "Enable and disable MongoDB with the OpenVidu CLI"
description: "Control the bundled MongoDB service, the database behind OpenVidu Dashboard, OpenVidu Meet and analytics storage, with the OpenVidu CLI."
---

# Enable and disable MongoDB

--8<-- "self-hosting-cli/common/cli-chip.md"

These features use MongoDB:

- OpenVidu Dashboard
- OpenVidu Meet
- Analytics (sent by OpenVidu Server)

## MongoDB follows the modules

On PRO and on a local stack, MongoDB starts and stops with the modules that need it, `dashboard` and `meet`. To stop it, [disable both](enable-disable-modules.md):

```bash
ov stack module rm dashboard
ov stack module rm meet
```

You lose the features of those modules.

## Force it on a Community server

=== "OpenVidu **COMMUNITY**{ .openvidu-tag .openvidu-community-tag }"

    On a COMMUNITY server MongoDB always runs, whatever the modules. A setting turns it off:

    ```bash
    # Disable the bundled MongoDB service (and the services that depend on it)
    ov stack config set openviduStack.mongo.enabled=false

    # Enable it again
    ov stack config set openviduStack.mongo.enabled=true
    ```

    To use your own MongoDB, see [Use an external MongoDB](external-mongodb.md).

=== "OpenVidu **PRO**{ .openvidu-tag .openvidu-pro-tag }"

    PRO has no such setting: add or remove the modules.

Then check the services with `ov stack status`.
