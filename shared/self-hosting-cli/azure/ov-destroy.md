`ov stack destroy`, from the stack's directory, deletes OpenVidu and the machines. Choose what happens to the recordings and OpenVidu Meet data: `--keep-data` moves the storage account to a resource group of its own, `<group>-data`, and `--delete-data` deletes it.

```bash
ov stack destroy --keep-data      # keeps the recordings
ov stack destroy --delete-data    # deletes everything
```

- Add **`--keep-infrastructure`** to remove OpenVidu and leave the machines running. They still cost money.
- A storage account of your own is never deleted.
