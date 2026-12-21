`ov stack destroy`, from the stack's directory, deletes OpenVidu and the machines. Choose what happens to the recordings and OpenVidu Meet data: `--keep-data` leaves the S3 bucket, and `--delete-data` deletes it.

```bash
ov stack destroy --keep-data      # keeps the recordings
ov stack destroy --delete-data    # deletes everything
```

- Add **`--keep-infrastructure`** to remove OpenVidu and leave the machines running. They still cost money.
- Buckets of your own are never deleted.

!!! warning "Reusing a stack name"

    For several days, a new stack with the **same name in the same region** fails to deploy, because Secrets Manager keeps the deleted secret. To free the name, run `aws secretsmanager delete-secret --secret-id <secret> --force-delete-without-recovery`, where `<secret>` is the name on the `credentials:` line of the deploy.
