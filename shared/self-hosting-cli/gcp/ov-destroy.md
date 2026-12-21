`ov stack destroy`, from the stack's directory, deletes OpenVidu and the machines. Choose what happens to the recordings and OpenVidu Meet data: `--keep-data` leaves the Cloud Storage bucket, and `--delete-data` deletes it.

```bash
ov stack destroy --keep-data      # keeps the recordings
ov stack destroy --delete-data    # deletes everything
```

- Add **`--keep-infrastructure`** to remove OpenVidu and leave the machines running. They still cost money.
- Buckets of your own are never deleted.

!!! warning "Do not use `terraform destroy`"

    It deletes the recordings without asking.
