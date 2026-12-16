Without a domain, the stack uses an `sslip.io` name with a Let's Encrypt certificate, which is enough to try it out. For anything else, add `--domain-name openvidu.example.com` to the deploy and choose a certificate:

- **`--certificate-type letsencrypt`**, the default.
- **`--certificate-type owncert`**, with the paths of the PEM files of your own certificate:

    ```bash
    --domain-name openvidu.example.com --certificate-type owncert \
      --owncert-public-key fullchain.pem \
      --owncert-private-key privkey.pem
    ```

Who creates the DNS record depends on where the domain is:

- **In a Route 53 hosted zone of the same account**: the deploy creates it. If the domain already has a record there, the deploy stops: delete that record, or pass `--param HostedZoneId=` to create it yourself.

- **Anywhere else**: you do. Create the `A` record as soon as the deploy prints it. COMMUNITY waits for the record before finishing. PRO finishes without it, and tells you it is the one step left.

If two Route 53 zones have the same name, choose one with `--param HostedZoneId=<id>`.
