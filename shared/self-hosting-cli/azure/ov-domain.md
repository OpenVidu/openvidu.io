Without a domain, the stack uses an `sslip.io` name with a Let's Encrypt certificate, which is enough to try it out. For anything else, use your own domain:

=== "Let's Encrypt on your domain"

    Add `--domain-name openvidu.example.com --certificate-type letsencrypt` to the deploy. About four minutes later, when the machine exists, create an `A` record from your domain to its public IP. This prints it, with the resource group and deployment names the plan showed:

    ```bash
    az deployment group show --resource-group <group> --name <deployment> \
      --query properties.outputs.publicIp.value -o tsv
    ```

    The deploy finishes once the domain resolves. Until then it reports `URL not answering yet`.

=== "Your own certificate (`owncert`)"

    Add these flags to the deploy, with the paths of the PEM files:

    ```bash
    --domain-name openvidu.example.com --certificate-type owncert \
      --owncert-public-key fullchain.pem \
      --owncert-private-key privkey.pem
    ```

    Then create the `A` record as in the other tab.
