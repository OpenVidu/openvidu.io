---
title: "Customize the Meet base path with the OpenVidu CLI"
description: "Serve OpenVidu Meet under a path of your choice in a stack deployed with the OpenVidu CLI, with one ov stack config set command."
---

# Customize OpenVidu Meet base path

--8<-- "self-hosting-cli/common/cli-chip.md"

OpenVidu Meet is at `https://your-domain/meet` by default. `MEET_BASE_PATH` changes that path.

## Configuration

From the stack's directory:

```bash
ov stack config set MEET_BASE_PATH=/custom-path
```

OpenVidu Meet is now at `https://your-domain/custom-path`.

## Setting `MEET_BASE_PATH` to `/` { #root-path }

With `MEET_BASE_PATH=/`, OpenVidu Meet is at the root of your domain. You then **cannot** [deploy your application alongside OpenVidu](../../../meet/embedded/deploy-your-app.md#deploy-alongside-openvidu) on port 6080: [deploy it in a separate environment](../../../meet/embedded/deploy-your-app.md#deploy-in-a-separate-environment).

## Update your application { #update-application }

If your application uses [OpenVidu Meet Embedded](../../../meet/embedded/intro.md), replace `/meet` with the new path in:

- **REST API URLs**: e.g. `https://your-domain/<MEET_BASE_PATH>/api/v1/rooms` instead of `https://your-domain/meet/api/v1/rooms`.
- **Web Component script tag**: update the `src` attribute to match the new path:

    ```html
    <script src="https://your-domain/<MEET_BASE_PATH>/v1/openvidu-meet.js"></script>
    ```

- **OpenVidu Meet app URL**: the app will be accessible at `https://your-domain/<MEET_BASE_PATH>` instead of `https://your-domain/meet`.
