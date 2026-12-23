---
title: "Back up and restore deployments of the OpenVidu CLI"
description: "Back up and restore the recordings, metrics and operational data of a stack deployed with the OpenVidu CLI, in MinIO or S3 and in MongoDB."
---

# Backup and restore OpenVidu deployments

--8<-- "self-hosting-cli/common/cli-chip.md"

## Overview

What you need to back up is:

- **The data**: recordings (in MinIO or S3), and statistics and OpenVidu Meet's rooms and users (in MongoDB).
- **The configuration**: the stack's directory on your machine, with `openvidu-stack.yml`. On COMMUNITY, also `/opt/openvidu/config/` and the Docker Compose files in `/opt/openvidu/`. On PRO, also the service files you edited: save each one with `ov stack config file get <doc> --out <file>`.

If you have a **COMMUNITY** server and want something simple, follow [A simple backup, step by step](#a-simple-backup). The rest of the page has four methods, for the other cases and to automate the copies:

1. Snapshots of the whole machines, with your provider.
2. A copy of `/opt/openvidu/`. COMMUNITY only.
3. A copy of the data of MinIO/S3 and MongoDB.
4. The backups of your external S3 and MongoDB.

!!! warning "PRO deployments on Kubernetes"

    Use [Method 3](#method-3-only-backup-data-from-minios3-and-mongodb) or, with external services, [Method 4](#method-4-only-snapshots-provided-by-external-services-used-for-s3-or-mongodb). **Method 2 does not copy the data of PRO**, and Method 1 has not been tested on it.

## A simple backup, step by step { #a-simple-backup }

It copies a **COMMUNITY** server into one file on your machine: the configuration, the recordings and the users and rooms of OpenVidu Meet. OpenVidu stops while it is copied, so do it when nobody is using it.

### Make the copy { #simple-backup }

Run this on your machine, from the stack's directory, with the address and the SSH key of your server:

1. Stop OpenVidu:

    ```bash
    cd my-stack
    ov stack stop
    ```

2. Copy it. It takes longer the more recordings you have:

    ```bash
    ssh -i ~/.ssh/id_ed25519 ubuntu@<server> "sudo tar -C /opt -czf - openvidu" > openvidu-backup.tar.gz
    ```

    Messages that end in `socket ignored` are normal.

3. Start it again:

    ```bash
    ov stack start
    ov stack status --wait
    ```

4. Check that the file is complete. It prints `OK`:

    ```bash
    gzip -t openvidu-backup.tar.gz && echo OK
    ```

Keep the file **outside the server**, and private: it has every password of the stack.

If the recordings are in an [external S3](external-s3.md) or in the storage of your cloud, they are not in this file. [Method 4](#method-4-only-snapshots-provided-by-external-services-used-for-s3-or-mongodb) says how to copy them.

### Restore it on the same server { #simple-restore }

This puts everything as it was when you made the copy. **What was created later is lost.**

1. Stop OpenVidu, from the stack's directory:

    ```bash
    ov stack stop
    ```

2. Put the copy in its place. What was there is kept aside, in `/opt/openvidu.old`:

    ```bash
    ssh -i ~/.ssh/id_ed25519 ubuntu@<server> "sudo mv /opt/openvidu /opt/openvidu.old && sudo tar -C /opt -xzf -" < openvidu-backup.tar.gz
    ```

3. Start it, and check it:

    ```bash
    ov stack start
    ov stack status --wait
    ov stack test
    ```

4. Enter OpenVidu Meet and check that your rooms and recordings are there. Then delete what you kept aside:

    ```bash
    ssh -i ~/.ssh/id_ed25519 ubuntu@<server> "sudo rm -r /opt/openvidu.old"
    ```

### Restore it on a new server { #simple-restore-new-server }

If you lost the server:

1. Deploy OpenVidu on the new one, with the **same version** of `ov` and the same domain, in a new directory. Follow the [installation guide](../single-node/on-premises/install.md#deploy).

2. Restore the copy there, with the [steps above](#simple-restore) and the address of the new server.

3. The passwords are now those of the copy, so create the stack's directory again from the server, with another name:

    ```bash
    cd ..
    ov stack import restored-stack --ssh ubuntu@<new-server> --ssh-key ~/.ssh/id_ed25519
    cd restored-stack
    ov stack test
    ```

    From now on use this directory, and delete the one of the first step.

4. Point the DNS record of the domain to the new server.

!!! tip "Try it before you need it"

    A copy you have never restored may not work. Restore it once on a test server.

## Which backup method should I use?

First check if your S3 and MongoDB are external, from the stack's directory:

```bash
ov stack config get EXTERNAL_S3_ENDPOINT
ov stack config get EXTERNAL_MONGO_URI
```

If a value is empty (on PRO, an error that says so), the stack runs that service itself.

| Your case | Method |
| --- | --- |
| COMMUNITY, and your provider has snapshots of the machines. It is the fastest to restore. | [Method 1](#method-1-direct-snapshots-of-openvidu-nodes-via-your-infrastructure-provider) |
| COMMUNITY, without snapshots. | [Method 2](#method-2-file-level-snapshots-of-optopenvidu-on-master-nodes) |
| PRO, or you want to move the data to another deployment. | [Method 3](#method-3-only-backup-data-from-minios3-and-mongodb) |
| Your S3 and MongoDB are external. | [Method 4](#method-4-only-snapshots-provided-by-external-services-used-for-s3-or-mongodb) |

## Method 1: Direct snapshots of OpenVidu nodes via your infrastructure provider

A snapshot of the machine copies everything, with the disks of MinIO and MongoDB.

1. Choose the machines: the only one on a Single Node, and every master node on Elastic and High Availability. Media nodes keep no data.
2. Create the snapshots as your provider explains:
    - AWS: [Amazon EBS snapshots :fontawesome-solid-external-link:{.external-link-icon}](https://docs.aws.amazon.com/ebs/latest/userguide/ebs-snapshots.html){:target="_blank"} and [Amazon Machine Images (AMIs) :fontawesome-solid-external-link:{.external-link-icon}](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/AMIs.html){:target="_blank"}.
    - Azure: [VM backups from VM settings :fontawesome-solid-external-link:{.external-link-icon}](https://learn.microsoft.com/en-us/azure/backup/backup-azure-vms-first-look-arm){:target="_blank"}.
    - Google Cloud: [Backup and DR Service for Compute Engine instances and disks :fontawesome-solid-external-link:{.external-link-icon}](https://docs.cloud.google.com/backup-disaster-recovery/docs/concepts/backupdr-for-compute-engine?hl=en){:target="_blank"}.
    - DigitalOcean: [Snapshots :fontawesome-solid-external-link:{.external-link-icon}](https://docs.digitalocean.com/products/snapshots/){:target="_blank"}.
    - Oracle Cloud: [Block volume backups :fontawesome-solid-external-link:{.external-link-icon}](https://docs.oracle.com/en-us/iaas/Content/Block/Concepts/blockvolumebackups.htm){:target="_blank"}.
3. Schedule them with your provider, so you always have a recent one.
4. To restore, create a machine from the snapshot and update the DNS or the load balancer.
5. Follow [After restore](#after-restore).

## Method 2: File-level snapshots of `/opt/openvidu/` on master nodes

Copies `/opt/openvidu/`, with the configuration and the data, using [restic :fontawesome-solid-external-link:{.external-link-icon}](https://restic.net/){:target="_blank"}.

Run it on the server.

### Prerequisites

- A [compatible backend storage for restic :fontawesome-solid-external-link:{.external-link-icon}](https://restic.readthedocs.io/en/v0.18.1/030_preparing_a_new_repo.html){:target="_blank"}.
- Enough space there. The first copy is complete, and the next ones only store what changed.

!!! warning
    This method is for COMMUNITY: it does not copy the data of PRO.

### Backup and Restore example

This example stores the copies in an [S3 service :fontawesome-solid-external-link:{.external-link-icon}](https://restic.readthedocs.io/en/v0.18.1/030_preparing_a_new_repo.html#amazon-s3){:target="_blank"}.

On the server, set these variables with your own values:

```bash
export RESTIC_REPOSITORY="s3:https://backup.example.com/openvidu-backups"
export RESTIC_PASSWORD="<RESTIC_PASSWORD>"
export OV_RESTIC_CACHE="/var/lib/openvidu-backups-restic/cache"
export AWS_ACCESS_KEY_ID="<BACKUP_S3_ACCESS_KEY>"
export AWS_SECRET_ACCESS_KEY="<BACKUP_S3_SECRET_KEY>"
export AWS_DEFAULT_REGION="<S3_REGION>"
```

- `RESTIC_REPOSITORY`: where the copies are stored, for example `s3:https://s3.amazonaws.com/<bucket>`.
- `RESTIC_PASSWORD`: encrypts the copies. **Without it you cannot restore them.**
- `OV_RESTIC_CACHE`: a local directory for restic.
- `AWS_ACCESS_KEY_ID` and `AWS_SECRET_ACCESS_KEY`: the credentials of the bucket.
- `AWS_DEFAULT_REGION`: the region of the bucket. With MinIO, any value.

=== "Backup"

    On the server:

    1. Export the variables above.

    2. Name the server:

        ```bash
        export RESTIC_HOST_TAG="single-node"
        ```

    3. Prepare the cache directory (first run only):

        ```bash
        sudo mkdir -p "$OV_RESTIC_CACHE"
        sudo chmod 700 "$OV_RESTIC_CACHE"
        ```

    4. Create the repository (first run only). The bucket must already exist:

        ```bash
        sudo docker run --rm \
            -v "$OV_RESTIC_CACHE":/root/.cache/restic \
            -e RESTIC_REPOSITORY="$RESTIC_REPOSITORY" \
            -e RESTIC_PASSWORD="$RESTIC_PASSWORD" \
            -e AWS_ACCESS_KEY_ID="$AWS_ACCESS_KEY_ID" \
            -e AWS_SECRET_ACCESS_KEY="$AWS_SECRET_ACCESS_KEY" \
            -e AWS_DEFAULT_REGION="$AWS_DEFAULT_REGION" \
            restic/restic:latest init
        ```

    5. Create a snapshot of `/opt/openvidu/`:

        ```bash
        sudo docker run --rm \
            --hostname "$RESTIC_HOST_TAG" \
            -v "$OV_RESTIC_CACHE":/root/.cache/restic \
            -v /opt/openvidu:/opt/openvidu:ro \
            -e RESTIC_REPOSITORY="$RESTIC_REPOSITORY" \
            -e RESTIC_PASSWORD="$RESTIC_PASSWORD" \
            -e AWS_ACCESS_KEY_ID="$AWS_ACCESS_KEY_ID" \
            -e AWS_SECRET_ACCESS_KEY="$AWS_SECRET_ACCESS_KEY" \
            -e AWS_DEFAULT_REGION="$AWS_DEFAULT_REGION" \
            restic/restic:latest backup /opt/openvidu \
                --host "${RESTIC_HOST_TAG:?mandatory}" \
                --tag openvidu \
                --tag master
        ```

    6. Check that the copy is there:

        ```bash
        sudo docker run --rm \
            -v "$OV_RESTIC_CACHE":/root/.cache/restic \
            -e RESTIC_REPOSITORY="$RESTIC_REPOSITORY" \
            -e RESTIC_PASSWORD="$RESTIC_PASSWORD" \
            -e AWS_ACCESS_KEY_ID="$AWS_ACCESS_KEY_ID" \
            -e AWS_SECRET_ACCESS_KEY="$AWS_SECRET_ACCESS_KEY" \
            -e AWS_DEFAULT_REGION="$AWS_DEFAULT_REGION" \
            restic/restic:latest snapshots --host "${RESTIC_HOST_TAG:?mandatory}"
        ```

=== "Restore"

    On the server:

    1. Stop OpenVidu:

        ```bash
        sudo systemctl stop openvidu
        ```

    2. Export the same variables as in the backup.

    3. Name the server as in the backup:

        ```bash
        export RESTIC_HOST_TAG="single-node"
        ```

    4. See which copies there are:

        ```bash
        sudo docker run --rm \
            -v "$OV_RESTIC_CACHE":/root/.cache/restic \
            -e RESTIC_REPOSITORY="$RESTIC_REPOSITORY" \
            -e RESTIC_PASSWORD="$RESTIC_PASSWORD" \
            -e AWS_ACCESS_KEY_ID="$AWS_ACCESS_KEY_ID" \
            -e AWS_SECRET_ACCESS_KEY="$AWS_SECRET_ACCESS_KEY" \
            -e AWS_DEFAULT_REGION="$AWS_DEFAULT_REGION" \
            restic/restic:latest snapshots --host "${RESTIC_HOST_TAG:?mandatory}"
        ```

    5. Restore one into a temporary directory:

        Remove any previous restore data and create a fresh directory:

        ```bash
        sudo rm -rf /tmp/openvidu-restore
        sudo mkdir -p /tmp/openvidu-restore
        ```

        Its ID is in the list above:

        ```bash
        export SNAPSHOT_ID="<SNAPSHOT_ID>"
        ```

        ```bash
        sudo docker run --rm \
            -v "$OV_RESTIC_CACHE":/root/.cache/restic \
            -v /tmp/openvidu-restore:/restore \
            -e RESTIC_REPOSITORY="$RESTIC_REPOSITORY" \
            -e RESTIC_PASSWORD="$RESTIC_PASSWORD" \
            -e AWS_ACCESS_KEY_ID="$AWS_ACCESS_KEY_ID" \
            -e AWS_SECRET_ACCESS_KEY="$AWS_SECRET_ACCESS_KEY" \
            -e AWS_DEFAULT_REGION="$AWS_DEFAULT_REGION" \
            restic/restic:latest restore "$SNAPSHOT_ID" \
                --host "${RESTIC_HOST_TAG:?mandatory}" \
                --target /restore
        ```

    6. Delete the current `/opt/openvidu/`:

        ```bash
        sudo rm -rf /opt/openvidu/
        ```

    7. Put the copy in its place:

        ```bash
        sudo rsync -aHAX /tmp/openvidu-restore/opt/openvidu/ /opt/openvidu/
        ```

    8. Start OpenVidu and, once you have checked it, delete the temporary directory:

        ```bash
        sudo systemctl start openvidu
        sudo rm -rf /tmp/openvidu-restore
        ```

    9. Follow [After restore](#after-restore).

## Method 3: Only backup data from MinIO/S3 and MongoDB

Copies only the data, using [restic :fontawesome-solid-external-link:{.external-link-icon}](https://restic.net/){:target="_blank"}. Run it from **another machine** that can reach your servers.

### Prerequisites

- Access from that machine to MinIO (port `9100`) and MongoDB (port `20000`):

    === "OpenVidu **COMMUNITY**{ .openvidu-tag .openvidu-community-tag }"

        Open both ports to that machine only. `OPENVIDU_NODE_IP` is the address of the server.

    === "OpenVidu **PRO**{ .openvidu-tag .openvidu-pro-tag }"

        Those ports are not open on the servers, so use an SSH tunnel through a master node:

        1. Get the `CLUSTER-IP` of both services:

            ```bash
            ssh ubuntu@<master> "sudo kubectl get services -A" | grep -E ' (mongodb|minio) '
            ```

        2. Open the tunnel, and leave it open until you finish:

            ```bash
            ssh -N -L 20000:<mongodb CLUSTER-IP>:27017 -L 9100:<minio CLUSTER-IP>:9000 ubuntu@<master>
            ```

        3. `OPENVIDU_NODE_IP` is `127.0.0.1`.

        On **High Availability** there is one MongoDB per master node, so use the `IP` of one of them instead. Any of them works for a backup, but **to restore it must be the primary one**:

        ```bash
        ssh ubuntu@<master> "sudo kubectl get pods -A -o wide" | grep -E ' mongodb-[0-9] '
        ```

    !!! info
        It also works from a node of the deployment, but it loads it and needs disk space there.

- Disk space on that machine for a full copy of the data.
- A [compatible backend storage for restic :fontawesome-solid-external-link:{.external-link-icon}](https://restic.readthedocs.io/en/v0.18.1/030_preparing_a_new_repo.html){:target="_blank"}.

Set these variables with your own values. Read those of OpenVidu with `ov stack config get <KEY>`:

```bash
export OV_BACKUP_DIR="$HOME/openvidu-backups"
export OPENVIDU_NODE_IP="<OPENVIDU_NODE_IP>"
export MONGO_ADMIN_USER="<MONGO_ADMIN_USER>"
export MONGO_ADMIN_PASSWORD="<MONGO_ADMIN_PASSWORD>"
# The following are only needed if you are using the default MinIO instance
# that comes with OpenVidu deployments. If you are using AWS S3
# or any other external S3-compatible service, skip these two variables.
export MINIO_ADMIN_USER="<MINIO_ADMIN_USER>"
export MINIO_ADMIN_PASSWORD="<MINIO_ADMIN_PASSWORD>"
# If you are using AWS S3, use the appropriate endpoint, e.g.:
# export RESTIC_REPOSITORY="s3:https://s3.amazonaws.com/<bucket>"
export RESTIC_REPOSITORY="s3:https://backup.example.com/openvidu-data"
export RESTIC_PASSWORD="<RESTIC_PASSWORD>"
export RESTIC_HOST_TAG="openvidu-data-backups"
export AWS_ACCESS_KEY_ID="<BACKUP_S3_ACCESS_KEY>"
export AWS_SECRET_ACCESS_KEY="<BACKUP_S3_SECRET_KEY>"
export AWS_DEFAULT_REGION="<S3_REGION>"
```

- `OPENVIDU_NODE_IP`: the address from the previous section.
- `MONGO_ADMIN_USER` and `MONGO_ADMIN_PASSWORD`: the keys `MONGO_ADMIN_USERNAME` and `MONGO_ADMIN_PASSWORD`.
- `MINIO_ADMIN_USER` and `MINIO_ADMIN_PASSWORD`: the keys `MINIO_ACCESS_KEY` and `MINIO_SECRET_KEY`. Not needed with an external S3.
- `RESTIC_REPOSITORY`: where the copies are stored, for example `s3:https://s3.amazonaws.com/<bucket>`.
- `RESTIC_PASSWORD`: encrypts the copies. **Without it you cannot restore them.**
- `RESTIC_HOST_TAG`: a name for this deployment, if you back up several.
- `AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY` and `AWS_DEFAULT_REGION`: the credentials and region of the bucket.

### Backup and Restore

=== "Backup"

    1. Create the directories (first run only):

        ```bash
        mkdir -p "$OV_BACKUP_DIR/backup/s3" "$OV_BACKUP_DIR/backup/mongodb"
        ```

    2. Create the repository (first run only). The bucket must already exist:

        ```bash
        docker run --rm \
            -e RESTIC_REPOSITORY="$RESTIC_REPOSITORY" \
            -e RESTIC_PASSWORD="$RESTIC_PASSWORD" \
            -e AWS_ACCESS_KEY_ID="$AWS_ACCESS_KEY_ID" \
            -e AWS_SECRET_ACCESS_KEY="$AWS_SECRET_ACCESS_KEY" \
            -e AWS_DEFAULT_REGION="$AWS_DEFAULT_REGION" \
            restic/restic:latest init
        ```

    3. Copy MongoDB:

        ```bash
        # Remove previous dumps
        sudo rm -rf "$OV_BACKUP_DIR/backup/mongodb/dump"

        # Create dump directory with correct permissions
        mkdir -p "$OV_BACKUP_DIR/backup/mongodb"
        sudo chown 999:999 "$OV_BACKUP_DIR/backup/mongodb"

        # Dump all databases with oplog for point-in-time recovery
        sudo docker run --rm \
            --network host \
            -v "$OV_BACKUP_DIR/backup/mongodb":/backup \
            mongo:latest mongodump \
                --host "${OPENVIDU_NODE_IP}" \
                --port 20000 \
                --username "${MONGO_ADMIN_USER}" \
                --password "${MONGO_ADMIN_PASSWORD}" \
                --out /backup/dump \
                --oplog

        # Remove admin database dump to avoid restoring users/roles
        sudo rm -rf "$OV_BACKUP_DIR/backup/mongodb/dump/admin"
        ```

        !!! warning
            Write down the user and password of the OpenVidu Meet administrator: you need them after restoring.

        !!! warning
            The users of MongoDB itself are not copied. To include them, skip the last command; the new deployment must then have the same MongoDB administrator.

    4. Copy the recordings:

        === "MinIO"

            ```bash
            sudo docker run --rm \
                --network host \
                --user "$(id -u):$(id -g)" \
                -v "$OV_BACKUP_DIR/backup/s3":/backup \
                -e AWS_ACCESS_KEY_ID="$MINIO_ADMIN_USER" \
                -e AWS_SECRET_ACCESS_KEY="$MINIO_ADMIN_PASSWORD" \
                -e AWS_DEFAULT_REGION="us-east-1" \
                amazon/aws-cli s3 sync \
                    --endpoint-url "http://${OPENVIDU_NODE_IP}:9100" \
                    "s3://openvidu-appdata" "/backup/openvidu-appdata"
            ```

            On High Availability, the bucket `openvidu-clusterdata` has the metrics and logs. To keep them, copy it the same way.

        === "AWS/External S3"

            ```bash
            # Export OpenVidu S3 credentials and region
            export OPENVIDU_AWS_ACCESS_KEY_ID=<YOUR_S3_ACCESS_KEY>
            export OPENVIDU_AWS_SECRET_ACCESS_KEY=<YOUR_S3_SECRET_KEY>
            export OPENVIDU_AWS_DEFAULT_REGION=<YOUR_S3_REGION>
            export OPENVIDU_S3_ENDPOINT="https://s3.${OPENVIDU_AWS_DEFAULT_REGION}.amazonaws.com"

            # The name of these buckets can be read with
            # ov stack config get EXTERNAL_S3_BUCKET_APP_DATA (and, for HA, externalS3.clusterDataBucket)
            export EXTERNAL_S3_BUCKET_APP_DATA="openvidu-appdata-xxxxx"

            # (Optional) EXTERNAL_S3_BUCKET_CLUSTER_DATA is only needed for High Availability deployments
            # and usually can be skipped because it only contains internal metrics cluster data.
            export EXTERNAL_S3_BUCKET_CLUSTER_DATA="openvidu-clusterdata-xxxxx"

            # Backup application data bucket
            sudo docker run --rm \
                --user "$(id -u):$(id -g)" \
                -v "$OV_BACKUP_DIR/backup/s3":/backup \
                -e AWS_ACCESS_KEY_ID="$OPENVIDU_AWS_ACCESS_KEY_ID" \
                -e AWS_SECRET_ACCESS_KEY="$OPENVIDU_AWS_SECRET_ACCESS_KEY" \
                -e AWS_DEFAULT_REGION="$OPENVIDU_AWS_DEFAULT_REGION" \
                amazon/aws-cli s3 sync \
                    --endpoint-url "$OPENVIDU_S3_ENDPOINT" \
                    "s3://${EXTERNAL_S3_BUCKET_APP_DATA}" "/backup/openvidu-appdata"

            # Optional: Cluster data bucket for HA deployments
            sudo docker run --rm \
                --user "$(id -u):$(id -g)" \
                -v "$OV_BACKUP_DIR/backup/s3":/backup \
                -e AWS_ACCESS_KEY_ID="$OPENVIDU_AWS_ACCESS_KEY_ID" \
                -e AWS_SECRET_ACCESS_KEY="$OPENVIDU_AWS_SECRET_ACCESS_KEY" \
                -e AWS_DEFAULT_REGION="$OPENVIDU_AWS_DEFAULT_REGION" \
                amazon/aws-cli s3 sync \
                    --endpoint-url "$OPENVIDU_S3_ENDPOINT" \
                    "s3://${EXTERNAL_S3_BUCKET_CLUSTER_DATA}" "/backup/openvidu-clusterdata"
            ```

    5. Store the copy in the repository:

        ```bash
        sudo docker run --rm \
            --hostname "$RESTIC_HOST_TAG" \
            -v "$OV_BACKUP_DIR/backup":/backup:ro \
            -e RESTIC_REPOSITORY="$RESTIC_REPOSITORY" \
            -e RESTIC_PASSWORD="$RESTIC_PASSWORD" \
            -e AWS_ACCESS_KEY_ID="$AWS_ACCESS_KEY_ID" \
            -e AWS_SECRET_ACCESS_KEY="$AWS_SECRET_ACCESS_KEY" \
            -e AWS_DEFAULT_REGION="$AWS_DEFAULT_REGION" \
            restic/restic:latest backup /backup \
                --host "${RESTIC_HOST_TAG:?mandatory}" \
                --tag openvidu \
                --tag data
        ```

        Only what changed is uploaded. You can then empty `$OV_BACKUP_DIR/backup/`.

    6. Check that the copy is there:

        ```bash
        sudo docker run --rm \
            -e RESTIC_REPOSITORY="$RESTIC_REPOSITORY" \
            -e RESTIC_PASSWORD="$RESTIC_PASSWORD" \
            -e AWS_ACCESS_KEY_ID="$AWS_ACCESS_KEY_ID" \
            -e AWS_SECRET_ACCESS_KEY="$AWS_SECRET_ACCESS_KEY" \
            -e AWS_DEFAULT_REGION="$AWS_DEFAULT_REGION" \
            restic/restic:latest snapshots --host "${RESTIC_HOST_TAG:?mandatory}"
        ```

=== "Restore"

    1. Set the same variables as in the backup.

    2. See which copies there are:

        ```bash
        sudo docker run --rm \
            -e RESTIC_REPOSITORY="$RESTIC_REPOSITORY" \
            -e RESTIC_PASSWORD="$RESTIC_PASSWORD" \
            -e AWS_ACCESS_KEY_ID="$AWS_ACCESS_KEY_ID" \
            -e AWS_SECRET_ACCESS_KEY="$AWS_SECRET_ACCESS_KEY" \
            -e AWS_DEFAULT_REGION="$AWS_DEFAULT_REGION" \
            restic/restic:latest snapshots --host "${RESTIC_HOST_TAG:?mandatory}"
        ```

    3. Download one, with its ID from the list above:

        ```bash
        # Clean previous restore data
        sudo rm -rf "$OV_BACKUP_DIR/restore"
        # Create fresh restore directory
        mkdir -p "$OV_BACKUP_DIR/restore"

        # Export the snapshot ID to restore
        export SNAPSHOT_ID="<SNAPSHOT_ID>"

        # Restore snapshot
        sudo docker run --rm \
            -v "$OV_BACKUP_DIR/restore":/restore \
            -e RESTIC_REPOSITORY="$RESTIC_REPOSITORY" \
            -e RESTIC_PASSWORD="$RESTIC_PASSWORD" \
            -e AWS_ACCESS_KEY_ID="$AWS_ACCESS_KEY_ID" \
            -e AWS_SECRET_ACCESS_KEY="$AWS_SECRET_ACCESS_KEY" \
            -e AWS_DEFAULT_REGION="$AWS_DEFAULT_REGION" \
            restic/restic:latest restore "$SNAPSHOT_ID" --target /restore \
                --host "${RESTIC_HOST_TAG:?mandatory}"
        ```

    4. Restore MongoDB. This **replaces** the current data:

        ```bash
        sudo docker run --rm \
            --network host \
            -v "$OV_BACKUP_DIR/restore/backup/mongodb":/backup \
            mongo:latest mongorestore \
                --host "${OPENVIDU_NODE_IP}" \
                --port 20000 \
                --username "${MONGO_ADMIN_USER}" \
                --password "${MONGO_ADMIN_PASSWORD}" \
                --authenticationDatabase admin \
                --drop \
                /backup/dump
        ```

        !!! warning
            On High Availability, this error means the tunnel goes to a MongoDB that is not the primary one. Open it to another one and try again:

            ```
            Failed: openvidu.events: error dropping collection: (NotWritablePrimary) not primary
            ```

    5. Restore the recordings:

        === "MinIO"

            ```bash
            sudo docker run --rm \
                --network host \
                --user "$(id -u):$(id -g)" \
                -v "$OV_BACKUP_DIR/restore/backup/s3":/backup \
                -e AWS_ACCESS_KEY_ID="$MINIO_ADMIN_USER" \
                -e AWS_SECRET_ACCESS_KEY="$MINIO_ADMIN_PASSWORD" \
                -e AWS_DEFAULT_REGION="us-east-1" \
                amazon/aws-cli s3 sync \
                    --endpoint-url "http://${OPENVIDU_NODE_IP}:9100" \
                    "/backup/openvidu-appdata" "s3://openvidu-appdata"
            ```

        === "AWS/External S3"

            ```bash
            # Export OpenVidu S3 credentials and region
            export OPENVIDU_AWS_ACCESS_KEY_ID=<YOUR_S3_ACCESS_KEY>
            export OPENVIDU_AWS_SECRET_ACCESS_KEY=<YOUR_S3_SECRET_KEY>
            export OPENVIDU_AWS_DEFAULT_REGION=<YOUR_S3_REGION>
            export OPENVIDU_S3_ENDPOINT="https://s3.${OPENVIDU_AWS_DEFAULT_REGION}.amazonaws.com"

            # The name of these buckets can be read with
            # ov stack config get EXTERNAL_S3_BUCKET_APP_DATA (and, for HA, externalS3.clusterDataBucket)
            export EXTERNAL_S3_BUCKET_APP_DATA="openvidu-appdata-xxxxx"
            # (Optional) EXTERNAL_S3_BUCKET_CLUSTER_DATA is only needed for High Availability deployments
            # and usually can be skipped because it only contains internal metrics cluster data.
            export EXTERNAL_S3_BUCKET_CLUSTER_DATA="openvidu-clusterdata-xxxxx"

            # Backup application data bucket
            sudo docker run --rm \
                --user "$(id -u):$(id -g)" \
                -v "$OV_BACKUP_DIR/restore/backup/s3":/backup \
                -e AWS_ACCESS_KEY_ID="$OPENVIDU_AWS_ACCESS_KEY_ID" \
                -e AWS_SECRET_ACCESS_KEY="$OPENVIDU_AWS_SECRET_ACCESS_KEY" \
                -e AWS_DEFAULT_REGION="$OPENVIDU_AWS_DEFAULT_REGION" \
                amazon/aws-cli s3 sync \
                    --endpoint-url "$OPENVIDU_S3_ENDPOINT" \
                    "/backup/openvidu-appdata" "s3://${EXTERNAL_S3_BUCKET_APP_DATA}"

            # Optional: Cluster data bucket for HA deployments
            sudo docker run --rm \
                --user "$(id -u):$(id -g)" \
                -v "$OV_BACKUP_DIR/restore/backup/s3":/backup \
                -e AWS_ACCESS_KEY_ID="$OPENVIDU_AWS_ACCESS_KEY_ID" \
                -e AWS_SECRET_ACCESS_KEY="$OPENVIDU_AWS_SECRET_ACCESS_KEY" \
                -e AWS_DEFAULT_REGION="$OPENVIDU_AWS_DEFAULT_REGION" \
                amazon/aws-cli s3 sync \
                    --endpoint-url "$OPENVIDU_S3_ENDPOINT" \
                    "/backup/openvidu-clusterdata" "s3://${EXTERNAL_S3_BUCKET_CLUSTER_DATA}"
            ```


    6. Once you have checked it, delete the local copy:

        ```bash
        sudo rm -rf "$OV_BACKUP_DIR/restore"
        ```

!!! info
    If a MongoDB or MinIO command fails, use an image of the same version as your deployment: see the [release notes](../../releases.md).

## Method 4: Only snapshots provided by external services used for S3 or MongoDB

Use the backups of your providers.

- **S3/Object storage providers**
    - AWS S3: [AWS Backup for S3 :fontawesome-solid-external-link:{.external-link-icon}](https://docs.aws.amazon.com/aws-backup/latest/devguide/s3-backups.html){:target="_blank"}
    - Azure Storage: [Blob storage snapshots :fontawesome-solid-external-link:{.external-link-icon}](https://learn.microsoft.com/azure/storage/blobs/snapshots-overview){:target="_blank"}
    - Google Cloud Storage: implement [Object Versioning and Retention :fontawesome-solid-external-link:{.external-link-icon}](https://docs.cloud.google.com/storage/docs/object-versioning){:target="_blank"}

- **MongoDB providers**
    - MongoDB Atlas: [Cloud backups and snapshots :fontawesome-solid-external-link:{.external-link-icon}](https://www.mongodb.com/docs/atlas/backup/cloud-backup/snapshot-management/){:target="_blank"}
    - AWS DocumentDB: [DocumentDB Backups and snapshots :fontawesome-solid-external-link:{.external-link-icon}](https://docs.aws.amazon.com/documentdb/latest/devguide/backup_restore.html){:target="_blank"}
    - Azure Cosmos DB for MongoDB: [Online backup and on-demand data restore in Azure Cosmos DB :fontawesome-solid-external-link:{.external-link-icon}](https://learn.microsoft.com/en-us/azure/cosmos-db/online-backup-and-restore){:target="_blank"}

## After restore

From the stack's directory:

1. **Check the domain.** If the address of the machines or the domain changed, update the DNS records and the configuration:

    ```bash
    ov stack config get domain-name
    ov stack config set domain-name=openvidu.example.com   # only if it changed
    ```

2. **Check the addresses of the machines**, if they changed:

    === "OpenVidu **COMMUNITY**{ .openvidu-tag .openvidu-community-tag }"

        Import the stack again with its new address: `ov stack import --ssh <user>@<new address> --ssh-key <key> --replace`.

    === "OpenVidu **PRO**{ .openvidu-tag .openvidu-pro-tag }"

        The private addresses of the nodes cannot change. Deploy a new stack and restore the data into it with [Method 3](#method-3-only-backup-data-from-minios3-and-mongodb).

3. **Check that every service is running**:

    ```bash
    ov stack status --wait
    ov stack test
    ```

4. **Check the data**: recordings, statistics, and the rooms of OpenVidu Meet.

5. **On a cloud, with [Method 1](#method-1-direct-snapshots-of-openvidu-nodes-via-your-infrastructure-provider)**, check the security groups, permissions and networks of the new machines.
