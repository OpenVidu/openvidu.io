Without a domain, the stack uses an `sslip.io` name with a Let's Encrypt certificate, which is enough to try it out. For anything else, use your own domain:

```bash
ov stack deploy openvidu --cloud gcp --gcp-project my-project \
  --edition pro --openvidu-pro-license <your-license> \
  --domain-name openvidu.example.com --certificate-type letsencrypt --mode auto
```

- Create the `A` record as soon as the deploy prints it. COMMUNITY waits for the record before finishing. PRO finishes without it, and tells you it is the one step left.
- To use your own certificate, pass `--certificate-type owncert`, with `--owncert-public-key` and `--owncert-private-key` set to the paths of its PEM files.
