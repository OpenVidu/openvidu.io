The deploy prints the URL of the stack. OpenVidu Meet is at `/meet`, and OpenVidu Dashboard at `/dashboard/`.

Read the credentials from the stack's directory:

```bash
ov stack config get livekit-api-key
ov stack config get livekit-api-secret
ov stack config get meet-initial-admin-password      # user: admin
ov stack config get dashboard-admin-password
```

Your applications connect with `LIVEKIT_URL` (`wss://` and the domain of the stack), `LIVEKIT_API_KEY` and `LIVEKIT_API_SECRET`.

There is a copy of them in the stack's Secrets Manager secret, which is not updated if you change them later.

To log in to a machine (a master node, on Elastic and High Availability):

```bash
ssh -i .openvidu/aws/openvidu-<name>-key.pem ubuntu@<address>
```
