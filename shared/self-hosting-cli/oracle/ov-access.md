The deploy prints the URL of the stack. OpenVidu Meet is at `/meet`, and OpenVidu Dashboard at `/dashboard/`.

Read the credentials from the stack's directory:

```bash
ov stack config get livekit-api-key
ov stack config get livekit-api-secret
ov stack config get meet-initial-admin-password      # user: admin
ov stack config get dashboard-admin-password
```

Your applications connect with `LIVEKIT_URL` (`wss://` and the domain of the stack), `LIVEKIT_API_KEY` and `LIVEKIT_API_SECRET`.

There is a copy of them in the stack's vault, which is not updated if you change them later.

To log in to a machine:

=== "OpenVidu **COMMUNITY**{ .openvidu-tag .openvidu-community-tag }"

    ```bash
    ssh -i .openvidu/oracle/openvidu-<name>-key.pem ubuntu@<address>
    ```

=== "OpenVidu **PRO**{ .openvidu-tag .openvidu-pro-tag }"

    The key is in Object Storage. The first command prints where, as `<bucket>/<object>`:

    ```bash
    terraform -chdir=.openvidu/oracle output -raw ssh_private_key_object
    oci os object get --bucket-name <bucket> --name <object> --file openvidu-key.pem
    chmod 600 openvidu-key.pem
    ssh -i openvidu-key.pem ubuntu@<master's public address>
    ```
