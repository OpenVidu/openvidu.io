`ov stack destroy` deletes OpenVidu and its machines. Choose what happens to the recordings and OpenVidu Meet data: `--keep-data` leaves the Object Storage bucket, and `--delete-data` deletes it.

```bash
ov stack destroy --keep-data      # keeps the recordings
ov stack destroy --delete-data    # deletes everything
```

On Elastic and High Availability you need `oci` and `jq` on your machine.

- Add **`--keep-infrastructure`** to remove OpenVidu and leave the machines running. They still cost money.
- Buckets and vaults of your own are never deleted.
- Oracle takes at least 7 days to delete the vault of the stack.
