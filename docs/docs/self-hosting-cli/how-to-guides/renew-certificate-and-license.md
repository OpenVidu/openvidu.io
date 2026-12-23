---
title: "Renew a certificate or a license with the OpenVidu CLI"
description: "What happens when the certificate or the PRO license of an OpenVidu stack expires, how to know when it does, and how to renew each one."
---

# Renew the certificate or the license

--8<-- "self-hosting-cli/common/cli-chip.md"

Two things of a stack can expire: its certificate and, on **PRO**{ .openvidu-tag .openvidu-pro-tag }, its license. This page explains how to know when, and how to renew them.

Run every command from [the stack's directory](../index.md#the-stack-directory):

```bash
cd my-stack
```

## The certificate { #the-certificate }

When it expires, browsers refuse to open OpenVidu and your application cannot connect.

### Do I have to renew it? { #do-i-have-to-renew-it }

See which type you have:

```bash
ov stack config get certificate-type
```

| Type | Who renews it |
| --- | --- |
| `letsencrypt`, `zerossl` | OpenVidu, by itself. Keep the domain pointing to the server and port `80/tcp` open to the internet. |
| `owncert` | **You**, with the steps below. |
| `selfsigned` | OpenVidu, by itself. Browsers never trust it: it is only for testing. |

High Availability on AWS is different: its certificate is in AWS Certificate Manager. See [its guide](create-configure-AWS-certificate.md).

### When does it expire? { #when-does-it-expire }

This shows the date of the certificate OpenVidu is using now. Change the domain for yours:

```console
$ echo | openssl s_client -connect openvidu.example.com:443 -servername openvidu.example.com 2>/dev/null | openssl x509 -noout -enddate
notAfter=Dec  1 00:00:00 2027 GMT
```

### Renew your own certificate { #renew-your-own-certificate }

You need the two files of the new certificate, in PEM format: the certificate with its chain (`fullchain.pem`) and its private key (`privkey.pem`).

**1. Check them**, without changing anything:

```bash
ov stack config set certificate-type=owncert \
  owncert-public-key=fullchain.pem owncert-private-key=privkey.pem --dry-run
```

If something is wrong, `ov` says what. For example, if you give it the expired files again:

```console
ov: the owncert certificate expired on 2025-02-01T00:00:00Z; renew it before deploying
```

It also refuses a certificate of another domain, and a key that is not the one of the certificate.

**2. Apply them.** It is the same command without `--dry-run`:

```bash
ov stack config set certificate-type=owncert \
  owncert-public-key=fullchain.pem owncert-private-key=privkey.pem
```

Only the proxy (`caddy-proxy`) restarts. OpenVidu does not answer for some seconds.

**3. Check the new date** with the [command above](#when-does-it-expire).

!!! tip "Put it in your calendar"

    `ov` warns you when you install a certificate that expires in less than 30 days, but nobody warns you later. Write down the date.

## The license { #the-license }

OpenVidu PRO checks its license while it runs, so the servers must be able to connect to the internet. A connection problem does not stop a stack that has been running for hours, but an expired license does.

### What you see { #what-you-see }

The web page does not open, and several services keep restarting:

```console
$ ov stack status
SERVICE                      NODES       READY   STATE
ov-livekit-server            my-server   0/1     restarting
ov-egress                    my-server   0/1     restarting
caddy-proxy                  my-server   0/1     restarting
ov-dashboard                 my-server   0/1     restarting
ov-licensing-daemon          my-server   0/1     restarting
…
```

The reason is in the logs of `ov-licensing-daemon`:

```console
$ ov stack logs ov-licensing-daemon --tail 1
[ov-licensing-daemon@my-server] … FATAL: initial usage report failed: License <your-license> is not valid
```

The other services only say `The licensing daemon could not be reached`.

### Change the license { #change-the-license }

1. Get the license from [your OpenVidu account :fontawesome-solid-external-link:{.external-link-icon}](../../../account.md){:target="_blank"}.

2. Give it to the stack:

    ```bash
    ov stack config set openvidu-pro-license=<your-license>
    ```

    This restarts the services that use the license, and cuts the rooms and recordings in progress. If you are changing a license that still works, do it when nobody is using OpenVidu.

3. Wait until everything is ready, and check it:

    ```bash
    ov stack status --wait
    ov stack test
    ```
