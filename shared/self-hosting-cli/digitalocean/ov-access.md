Your application connects to OpenVidu with three values:

- `LIVEKIT_URL`: the URL the deploy printed, as `wss://openvidu.example.com/` or `https://openvidu.example.com/` depending on the SDK.
- `LIVEKIT_API_KEY` and `LIVEKIT_API_SECRET`, which you read from the stack's directory:

    ```bash
    cd my-stack
    ov stack config get livekit-api-key
    ov stack config get livekit-api-secret
    ```

On the same URL, OpenVidu Meet is at `/meet` and OpenVidu Dashboard at `/dashboard/`. Their credentials:

```bash
ov stack config get meet-initial-admin-password      # user: admin
ov stack config get meet-initial-api-key             # OpenVidu Meet REST API and embedded
ov stack config get dashboard-admin-user
ov stack config get dashboard-admin-password
```

The stack's Space keeps a copy of them from the deploy, in `secrets.env`, which is not updated if you change them later.

Then [build your app](/docs/build-your-app/index.md) against the stack, or follow a [tutorial](/docs/tutorials/application-server/index.md).
