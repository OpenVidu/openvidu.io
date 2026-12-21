`ov stack destroy` deletes OpenVidu and its machines. Choose what happens to the recordings and OpenVidu Meet data: `--keep-data` leaves the Space, and `--delete-data` deletes it.

```bash
ov stack destroy --keep-data      # keeps the recordings
ov stack destroy --delete-data    # deletes everything
```

- Add **`--keep-infrastructure`** to remove OpenVidu and leave the machines running. They still cost money.
- Spaces of your own are never deleted.

!!! warning "A kept Space holds the stack's credentials"

    After a `--keep-data`, the Space still has `secrets.env` with the credentials of the stack and, on Elastic and High Availability, the SSH key of the media nodes. Delete them if you do not need them.
