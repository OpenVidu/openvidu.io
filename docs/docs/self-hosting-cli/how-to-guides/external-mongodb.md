---
title: "Use an external MongoDB with the OpenVidu CLI"
description: "Point OpenVidu at a MongoDB deployment you already run instead of the bundled instance, configured with the OpenVidu CLI."
---

# Use an External MongoDB with OpenVidu

--8<-- "self-hosting-cli/common/cli-chip.md"

OpenVidu can use a MongoDB of your own or a managed one, such as MongoDB Atlas. The one included is then not started.

When you supply an external connection string, the bundled MongoDB service is not started, to avoid running two instances simultaneously.

## Standard MongoDB deployments

### 1. Prepare the MongoDB connection string

A minimal URI looks like the following:

```text
mongodb://<USERNAME>:<PASSWORD>@<HOST>:27017/?authSource=admin&replicaSet=<REPLICA_SET_NAME>
```

You can also use `mongodb+srv://` URIs for Atlas or DNS SRV-based clusters.

### 2. Set the connection string

From the stack's directory:

```bash
ov stack config set EXTERNAL_MONGO_URI='mongodb://<USERNAME>:<PASSWORD>@<HOST>:27017/openvidu?authSource=admin'
```

Check with `ov stack status` that every service is ready. If not, check the connection string and that the nodes can reach MongoDB.

## Amazon DocumentDB

DocumentDB is compatible with MongoDB. Create a cluster with a username and password, and follow these steps.

!!! warning
    **There are no analytics with DocumentDB**, so [OpenVidu Dashboard](../../self-hosting/production-ready/observability/openvidu-dashboard.md) has no data to show. If you need them, use MongoDB.

!!! warning
    DocumentDB is only reachable inside its VPC. Allow the traffic from the OpenVidu nodes in the security groups.

### 1. Download the AWS trust store

Download the certificates that OpenVidu needs to trust DocumentDB:

```bash
wget -O mongodb_tls_ca.pem https://truststore.pki.rds.amazonaws.com/global/global-bundle.pem
```

### 2. Give the trust store to the services

On **COMMUNITY**{ .openvidu-tag .openvidu-community-tag }, copy the file to the server, into the deployment:

```bash
sudo mv mongodb_tls_ca.pem /opt/openvidu/mongodb_tls_ca.pem
```

Mount it into the services that use MongoDB, in `/opt/openvidu/docker-compose.override.yaml`:

```yaml
services:
  ov-livekit-server:
    volumes:
      - ./mongodb_tls_ca.pem:/certs/mongodb_tls_ca.pem:ro
  ov-dashboard:
    volumes:
      - ./mongodb_tls_ca.pem:/certs/mongodb_tls_ca.pem:ro
  ov-meet:
    volumes:
      - ./mongodb_tls_ca.pem:/certs/mongodb_tls_ca.pem:ro
```

!!! note "PRO deployments"

    How to do this on PRO is not documented yet.

### 3. Configure and apply

Set the connection string of your cluster, with the path where the file is mounted:

```bash
ov stack config set EXTERNAL_MONGO_URI='mongodb://<USERNAME>:<PASSWORD>@<CLUSTER_DOMAIN>.<AWS_REGION>.docdb.amazonaws.com:27017/?tls=true&tlsCAFile=/certs/mongodb_tls_ca.pem&replicaSet=rs0&readPreference=secondaryPreferred&retryWrites=false'
```

Then restart the stack:

```bash
ov stack restart
```
