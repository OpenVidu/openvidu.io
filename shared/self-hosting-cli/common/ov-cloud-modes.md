`--mode` chooses how the deploy runs. Without it, `ov` asks.

- **Auto**: `ov` takes care of everything. It creates the machines with your own cloud CLI and credentials, the machines install OpenVidu, and `ov` waits until the stack is up and ready to operate from your directory.
- **Assisted**: `ov` prints every command for you to review and run yourself, one step at a time.
