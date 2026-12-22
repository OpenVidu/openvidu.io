---
title: "OpenVidu CLI configuration system in depth"
description: "How OpenVidu configuration works: the global document, the service files, variable interpolation, rendering the runtime tree and the emergency overrides."
---

# OpenVidu configuration system in depth

--8<-- "self-hosting-cli/common/cli-chip.md"

This page explains how the configuration works inside. **You do not need it to change a setting**: for that, follow [How to change OpenVidu configuration](changing-config.md). Read it if you edit the files of the services and want to understand what you see in them.

The idea is that each value is written only once:

1. You write it in **`openvidu.yaml`**, the file with the general settings.
2. The files of the services do not repeat it. They have a **placeholder** in its place, such as `${openvidu.domain.name}`.
3. Before a service starts, OpenVidu replaces each placeholder with the real value.

So if you change the domain in `openvidu.yaml`, every service that uses it gets the new one. When you edit a service file, leave its placeholders as they are.

## How variable interpolation works

A placeholder can read from three places:

- **`${openvidu.<path>}`** reads `openvidu.yaml`, by path (`${openvidu.domain.name}`) or by its `openvidu.env` name (`${openvidu.DOMAIN_NAME}`).
- **`${node.<key>}`** reads `config/node.yaml`, with the values of that machine, such as its private IP.
- **`${ov.node.name}`**, **`${ov.node.role}`** and **`${ov.node.ip}`** are the name, role and address of the node.

Any other placeholder is an error. They accept the modifiers of [Docker Compose :fontawesome-solid-external-link:{.external-link-icon}](https://docs.docker.com/reference/compose-file/interpolation/){:target="_blank"}:

- `${openvidu.OPENVIDU_PRO_LICENSE:?mandatory}` fails if there is no value.
- `${node.privateIp:-127.0.0.1}` uses a default if there is no value.

An example from a Media Node's `livekit.yaml`:

```yaml
openvidu:
    license: ${openvidu.license}
    cluster_id: ${openvidu.domain.name}
    # On PRO, openvidu.node.private_ip is supplied per-pod by the
    # LIVEKIT_OPENVIDU_NODE_PRIVATE_IP environment variable, not by a placeholder.
```

!!! info "Two values that behave differently"

    - `turnDomain.name:` has no value, but `turnDomain.name: ''` does: an empty one.
    - A list becomes its items joined by commas.

## Render the configuration tree { #render-the-configuration-tree }

On COMMUNITY, `ov stack render` fills in the files of `config/` and writes the result in `data/runtime/`. It runs by itself every time OpenVidu starts. If a file has an error nothing is written, and it names the file and the key.

To render it without restarting anything:

```bash
sudo ov stack render --this-node
```

`--dry-run` only shows what would change. PRO has nothing to render by hand.

## Settings only one edition has { #settings-only-one-edition-has }

Almost every setting exists in both editions, with the same name. These are the exceptions:

| Setting | Edition | Why |
| --- | --- | --- |
| `openviduStack.rtcEngine` | PRO | the Pro media engine (`--rtc-engine`) |
| `openviduStack.license` | PRO | the license (`--openvidu-pro-license`) |
| `openviduStack.meet.captionsEnabled`, `openviduStack.meet.initialWebhook.*` | PRO | on COMMUNITY, they are set in [`meet.env`](reference.md#meetenv) |
| `openviduStack.v2compatibility.webhook.*` | PRO | V2 Compatibility is a PRO module |
| `openviduStack.externalAzureBlob.clusterDataContainerName` | PRO | the cluster's own data, which one machine does not have |
| `openviduStack.externalS3.clusterDataBucket` | PRO | the cluster's own data, which one machine does not have |
| `infrastructure.offlineMediaNodes` | PRO | media nodes of Elastic and HA |
| `openviduStack.credentials.mongoReplicaSetKey` | COMMUNITY | the chart generates the replica set's keyfile itself |
| `openviduStack.mongo.enabled` | COMMUNITY | on Kubernetes MongoDB follows the modules |
| Host-network ports (`openviduStack.mongo.internalPort`, `openviduStack.redis.internalPort`, `openviduStack.minio.apiInternalPort`…) | COMMUNITY | on Kubernetes a Service fixes them |

On PRO, the values of the chart that have no setting go in [`cluster-overrides.yaml`](#emergency-overrides).

## Emergency overrides { #emergency-overrides }

Use this only when the configuration cannot do what you need.

=== "OpenVidu **COMMUNITY**{ .openvidu-tag .openvidu-community-tag }"

    Add what you need to `/opt/openvidu/docker-compose.override.yaml` on the server, with the syntax of Docker Compose, and run `sudo systemctl restart openvidu`. `ov` never changes this file.

    ```yaml
    services:
      ov-egress:
        environment:
          MY_VARIABLE: my-value
      grafana:
        ports:
          - "3000:3000"
      my-app:
        image: my-registry/my-app:1.4
        network_mode: host
    ```

=== "OpenVidu **PRO**{ .openvidu-tag .openvidu-pro-tag }"

    Edit the document `cluster-overrides.yaml` with `ov stack config file edit cluster-overrides.yaml`. `ov` never changes it, and applies it on every update. It has four sections:

    - **`services`**: environment variables for a service.
    - **`values`**: values of the chart that have no setting of their own.
    - **`patches`**: changes to any Kubernetes object of the stack.
    - **`objects`**: Kubernetes objects of your own.

    ```yaml
    services:
      ov-egress:
        environment:
          MY_VARIABLE: my-value
    values:
      ovEgress:
        resources:
          limits:
            memory: 4Gi
    ```

    Nothing related to the license can be changed here. To download every image from a private registry:

    ```yaml
    values:
      images:
        registry: mirror.example:5000
    ```
