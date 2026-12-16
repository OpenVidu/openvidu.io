The certificate is one of these two:

- **`selfsigned`**, the default. Browsers warn about it: use it only to try the topology out.
- **`owncert`**, for production: your own certificate for your domain. Add these flags to the command above, with the paths of its PEM files:

    ```bash
    --domain-name openvidu.example.com --certificate-type owncert \
      --owncert-public-key fullchain.pem \
      --owncert-private-key privkey.pem
    ```

Let's Encrypt and ZeroSSL do **not** work on this topology.
