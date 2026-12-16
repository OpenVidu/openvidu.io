The deploy prints the URL of the stack. OpenVidu Meet is at `/meet`, and OpenVidu Dashboard at `/dashboard/`.

Read the credentials from the stack's directory:

```bash
ov stack config get livekit-api-key
ov stack config get livekit-api-secret
ov stack config get meet-initial-admin-password      # user: admin
ov stack config get dashboard-admin-password
```

Your applications connect with `LIVEKIT_URL` (`wss://` and the domain of the stack), `LIVEKIT_API_KEY` and `LIVEKIT_API_SECRET`.

There is a copy of them in Secret Manager, which is not updated if you change them later.

To log in to a machine:

=== "OpenVidu **COMMUNITY**{ .openvidu-tag .openvidu-community-tag }"

    ```bash
    ssh -i .openvidu/gcp/openvidu-<name>-key.pem ubuntu@<address>
    ```

=== "OpenVidu **PRO**{ .openvidu-tag .openvidu-pro-tag }"

    `terraform -chdir=.openvidu/gcp output -raw ssh_command` prints the exact command:

    ```bash
    gcloud compute ssh <instance-name> --zone <zone> --project my-project
    ```
