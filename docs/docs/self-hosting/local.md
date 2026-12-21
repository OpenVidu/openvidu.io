---
title: "Install OpenVidu locally for development"
description: "Run a full OpenVidu deployment on your own machine with Docker Compose, with certificates that let you test from other devices on your network."
---

# OpenVidu Local installation (Development)

!!! tip "Try the OpenVidu CLI"

    On Linux, you can also deploy OpenVidu Local with the [OpenVidu CLI](../self-hosting-cli/local.md) **BETA**{ .openvidu-tag .openvidu-beta-tag }, one tool (`ov`) that deploys and operates OpenVidu with the same commands everywhere. It is where self-hosting OpenVidu is heading; while it is in beta, Scripts remain the stable option.

For development purposes, we provide an [easy-to-install local deployment :fontawesome-solid-external-link:{.external-link-icon}](https://github.com/OpenVidu/openvidu-local-deployment){:target="_blank"} based on Docker Compose that automatically configures all the necessary services for OpenVidu, allowing you to develop and test your applications seamlessly.

## Installation instructions

First, make sure you have the following prerequisites:

=== ":fontawesome-brands-windows:{.icon .lg-icon .tab-icon} Windows"

    - Install [Docker Desktop :fontawesome-solid-external-link:{.external-link-icon}](https://docs.docker.com/desktop/setup/install/windows-install/){:target="_blank"}

=== ":simple-apple:{.icon .lg-icon .tab-icon} macOS"

    - Install [Docker Desktop :fontawesome-solid-external-link:{.external-link-icon}](https://docs.docker.com/desktop/setup/install/mac-install/){:target="_blank"}

=== ":simple-linux:{.icon .lg-icon .tab-icon} Linux"

    - Install [Docker :fontawesome-solid-external-link:{.external-link-icon}](https://docs.docker.com/engine/install/#supported-platforms){:target="_blank"}
    - Install [Docker Compose :fontawesome-solid-external-link:{.external-link-icon}](https://docs.docker.com/compose/install/linux/){:target="_blank"}

The installation consists of cloning a repository and running a script to configure your local IP address in the deployment. Then, you can start, stop, and manage your deployment with Docker Compose.

To install OpenVidu locally, follow these steps:

=== "OpenVidu **COMMUNITY**{ .openvidu-tag .openvidu-community-tag }"

    1.  Clone the following repository:

        ```bash
        git clone https://github.com/OpenVidu/openvidu-local-deployment -b 3.10.0
        ```

        !!! info
            
            To use a specific OpenVidu version, switch to the desired tag with `git checkout <version>`, e.g., `git checkout 3.0.0`. By default, the latest version is used.

    2.  Configure the local deployment

        === ":fontawesome-brands-windows:{.icon .lg-icon .tab-icon} Windows"

            ```powershell
            cd openvidu-local-deployment/community
            .\configure_lan_private_ip_windows.bat
            ```

        === ":simple-apple:{.icon .lg-icon .tab-icon} macOS"

            ```bash
            cd openvidu-local-deployment/community
            ./configure_lan_private_ip_macos.sh
            ```

        === ":simple-linux:{.icon .lg-icon .tab-icon} Linux"

            ```bash
            cd openvidu-local-deployment/community
            ./configure_lan_private_ip_linux.sh
            ```

    3.  Run OpenVidu

        ```bash
        docker compose up
        ```

=== "OpenVidu **PRO**{ .openvidu-tag .openvidu-pro-tag }"

    1.  Clone the following repository:

        ```bash
        git clone https://github.com/OpenVidu/openvidu-local-deployment -b 3.10.0
        ```

        !!! info
            
            To use a specific OpenVidu version, switch to the desired tag with `git checkout <version>`, e.g., `git checkout 3.0.0`. By default, the latest version is used.


    2.  Configure the local deployment

        === ":fontawesome-brands-windows:{.icon .lg-icon .tab-icon} Windows"

            ```powershell
            cd openvidu-local-deployment/pro
            .\configure_lan_private_ip_windows.bat
            ```

        === ":simple-apple:{.icon .lg-icon .tab-icon} macOS"

            ```bash
            cd openvidu-local-deployment/pro
            ./configure_lan_private_ip_macos.sh
            ```

        === ":simple-linux:{.icon .lg-icon .tab-icon} Linux"

            ```bash
            cd openvidu-local-deployment/pro
            ./configure_lan_private_ip_linux.sh
            ```

    3.  Run OpenVidu

        ```bash
        docker compose up
        ```

    !!! info
        
        <th colspan="2" class="title"><strong class="nowrap">OpenVidu <span class="openvidu-tag openvidu-pro-tag">PRO</span></strong></th> runs locally in evaluation mode for free for development and testing purposes. Some limits apply:

        - Maximum 8 Participants across all Rooms
        - Maximum 5 minutes duration per Room

        For a production environment, you need to [create an OpenVidu account :fontawesome-solid-external-link:{.external-link-icon}](../../account.md){:target="_blank"} to get a license key.
        There's a 15 day free trial waiting for you!

The deployment is ready when you see the following message:

```
 =========================================
 🎉 OpenVidu is ready! 🎉
 =========================================

 OpenVidu Server && LiveKit Server URLs:

     - From this machine:

         - http://localhost:7880
         - ws://localhost:7880

     - From other devices in your LAN:

         - https://xxx-yyy-zzz-www.openvidu-local.dev:7443
         - wss://xxx-yyy-zzz-www.openvidu-local.dev:7443

 =========================================

 OpenVidu Developer UI (services and passwords):

     - http://localhost:7880
     - https://xxx-yyy-zzz-www.openvidu-local.dev:7443

 =========================================
```

By visiting [http://localhost:7880](http://localhost:7880){:target="_blank"} you have the OpenVidu Developer UI available, with a summary of the deployed services and passwords. You can access the following services:

- **OpenVidu API (LiveKit compatible)** ([http://localhost:7880](http://localhost:7880){:target="_blank"}): the main API endpoint for your OpenVidu and LiveKit applications. OpenVidu v2 compatibility API is only available in OpenVidu **PRO**{ .openvidu-tag .openvidu-pro-tag }.
- **OpenVidu Dashboard** ([http://localhost:7880/dashboard](http://localhost:7880/dashboard){:target="_blank"}): a web application interface to visualize your Rooms, Ingress and Egress services.
- **MinIO** ([http://localhost:7880/minio-console](http://localhost:7880/minio-console){:target="_blank"}): an S3 storage service for recordings.
- **OpenVidu Meet** ([http://localhost:9080](http://localhost:9080){:target="_blank"}): a high-quality video calling service based on OpenVidu.

You just need to point your OpenVidu and LiveKit applications to `http://localhost:7880` or `ws://localhost:7880` and start developing. Check our [tutorials](../tutorials/application-client/index.md) for a step-by-step guide to developing your first application using OpenVidu.

## Configuration

### Configure your Application to use the Local Deployment

To point your applications to your local OpenVidu Local deployment, check the credentials at [http://localhost:7880](http://localhost:7880){:target="_blank"} or simply check the `.env` file. All access credentials for all services are defined in this file.

=== "OpenVidu **COMMUNITY**{ .openvidu-tag .openvidu-community-tag }"

    Your authentication credentials and URLs to point your applications to are:

    - **URL**: It must be `ws://localhost:7880` or `http://localhost:7880` depending on the SDK you are using.
    - **API Key**: The value in `.env` of `LIVEKIT_API_KEY`
    - **API Secret**: The value in `.env` of `LIVEKIT_API_SECRET`

=== "OpenVidu **PRO**{ .openvidu-tag .openvidu-pro-tag }"

    Your authentication credentials and URLs to point your applications to are:

    - Applications developed with LiveKit SDK:
        - **URL**: It must be `ws://localhost:7880/` or `http://localhost:7880/` depending on the SDK you are using.
        - **API Key**: The value in `.env` of `LIVEKIT_API_KEY`
        - **API Secret**: The value in `.env` of `LIVEKIT_API_SECRET`

    - Applications developed with OpenVidu v2:
        - **URL**: The value in `.env` of `DOMAIN_NAME` as a URL. For example, `http://localhost:7880`
        - **Username**: `OPENVIDUAPP`
        - **Password**: The value in `.env` of `LIVEKIT_API_SECRET`

If you want to use the OpenVidu Local deployment from other devices on your network, follow the instructions in the [next section](#accessing-your-local-deployment-from-other-devices-on-your-network).


### Configuring webhooks

To configure webhooks in your local deployment, simply open the `livekit.yaml` file and add the URL where you want to receive the events to the `webhooks` section:

```yaml
webhook:
    <LIVEKIT_API_KEY>:<LIVEKIT_API_SECRET>:
    urls:
        - <YOUR_WEBHOOK_URL>
```

If you are using _v2compatibility_ and want to receive webhooks for OpenVidu v2 applications, you can configure the webhooks in the `.env` file. For example:

```yaml
V2COMPAT_OPENVIDU_WEBHOOK_ENDPOINT=<YOUR_WEBHOOK_URL>
```

Where `<YOUR_WEBHOOK_URL>` is the URL where you want to receive the events.

## Accessing your local deployment from other devices on your network

Testing WebRTC applications can be challenging because devices require a secure context (HTTPS) to access the camera and microphone. When using LiveKit Open Source, this isn't an issue if you access your app from the same computer where the LiveKit Server is running, as `localhost` is considered a secure context even over plain HTTP. Consider the following architecture:

  ![Image title](../../assets/images/platform/self-hosting/local/livekit-architecture-light.svg#only-light){ width="450" style="border-radius: 8px" loading=lazy }
  ![Image title](../../assets/images/platform/self-hosting/local/livekit-architecture-dark.svg#only-dark){ width="450" style="border-radius: 8px" loading=lazy }

The simplest way to test your application is:

1. Run LiveKit Server on your computer.
2. Connect your app to LiveKit Server through `localhost`.
3. Serve both your application client and server from the same computer.
4. Access your app from `localhost` in a browser on the same computer.

This setup is straightforward, but what if you need to test your app from multiple devices simultaneously, including real mobile devices? In this case, you must use a secure context (HTTPS), which introduces two challenges:

1. LiveKit Server open source does not natively support HTTPS. You'll need a reverse proxy to serve LiveKit Server over HTTPS.
2. Even with HTTPS, your SSL certificate might not be valid for local network addresses. You'll need to accept it in the browser for web apps, and install it on mobile devices.

OpenVidu Local Deployment addresses these issues by providing a magic domain name `openvidu-local.dev` that resolves to any IP specified as a subdomain and provides a valid wildcard certificate for HTTPS. This is similar to services like [nip.io :fontawesome-solid-external-link:{.external-link-icon}](https://nip.io){:target="_blank"}, [traefik.me :fontawesome-solid-external-link:{.external-link-icon}](https://traefik.me){:target="_blank"}, or [localtls :fontawesome-solid-external-link:{.external-link-icon}](https://github.com/Corollarium/localtls){:target="_blank"}.

When using OpenVidu Local Deployment, you can access OpenVidu Server (which is 100% LiveKit compatible) and your app from any device on your local network with a valid HTTPS certificate. The following table shows the URLs to access the deployment and your application locally and from other devices on your network:

|                                   | Local access                                                   | Access from devices in your local network                                                                                      |
| --------------------------------- | -------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------- |
| Usage                             | Access only from the development machine                       | Access from any device connected to your local network. In the URLs below, replace **`xxx-yyy-zzz-www`{.nowrap}** with the local IP address of the development machine, replacing the dots (`.`) with dashes (`-`). You can find the configured local IP in the **`.env`** file in the **`LAN_PRIVATE_IP`** variable |
| Application Client (frontend)     | [http://localhost:5080](http://localhost:5080){:target="_blank"}                 | `https://xxx-yyy-zzz-www.openvidu-local.dev:5443`                            |
| Application Server (backend)      | [http://localhost:6080](http://localhost:6080){:target="_blank"}                 | `https://xxx-yyy-zzz-www.openvidu-local.dev:6443`                            |
| OpenVidu (LiveKit Compatible) URL | [http://localhost:7880](http://localhost:7880){:target="_blank"}                 | `https://xxx-yyy-zzz-www.openvidu-local.dev:7443`                            |

!!! info
    
    - If you are developing locally, use `localhost` to access the services, but if you want to test your application from other devices on your network, use the `openvidu-local.dev` URLs.
    - Replace `xxx-yyy-zzz-www` with your local IP address. You can find it in the `.env` file in the `LAN_PRIVATE_IP` variable.

!!! warning
    
    If the URL isn't working because the IP address is incorrect or the installation script couldn't detect it automatically, you can update the `LAN_PRIVATE_IP` value in the `.env` file and restart the deployment with `docker compose up`.


When developing web applications with this deployment, you can use the following code snippet to dynamically determine the appropriate URLs for the application server and the OpenVidu server based on the browser's current location. This approach allows you to seamlessly run your application on both your development machine and other devices within your local network without needing to manually adjust the URLs in your code.

```javascript
if (window.location.hostname === "localhost") {
  APPLICATION_SERVER_URL = "http://localhost:6080";
  OPENVIDU_URL = "ws://localhost:7880";
} else {
  APPLICATION_SERVER_URL = "https://" + window.location.hostname + ":6443";
  OPENVIDU_URL = "wss://" + window.location.hostname + ":7443";
}
```

## About `openvidu-local.dev` domain and SSL certificates

This setup simplifies the configuration of local OpenVidu deployments with SSL, making it easier to develop and test your applications securely on your local network by using the `openvidu-local.dev` domain and a wildcard SSL certificate valid for `*.openvidu-local.dev`. However, it's important to note that these certificates are publicly available and are not suitable for production use.

The HTTPS offered by `openvidu-local.dev` is intended for development or testing purposes with the sole goal of making your local devices trust your application (which is mandatory in WebRTC applications). For any other use case, it should be treated with the same security considerations as plain HTTP.

For production, you should consider deploying a [production-grade OpenVidu deployment](deployment-types.md#openvidu-single-node).
