---
title: "Troubleshooting an OpenVidu stack with the OpenVidu CLI"
description: "What to do when an OpenVidu stack does not work: find the problem in three commands, and fix the most common ones, symptom by symptom."
---

# Something does not work

--8<-- "self-hosting-cli/common/cli-chip.md"

Start with the three commands below: they find most problems. Then go to the symptom that matches yours.

Run every command from [the stack's directory](index.md#the-stack-directory):

```bash
cd my-stack
```

## Find the problem { #find-the-problem }

**1. Look at the services.** Every one should say `running`, with all its instances ready (`1/1`):

```console
$ ov stack status
SERVICE             NODES      READY   STATE
ov-livekit-server   10.0.0.3   0/1     restarting
ov-egress           10.0.0.3   1/1     running
caddy-proxy         10.0.0.3   1/1     running
…
```

| State | What it means | What to do |
| --- | --- | --- |
| `running` | It works. | Nothing. |
| `starting` | It is not ready yet. | Wait. It is normal for some minutes after a deploy or a restart. |
| `restarting` | It fails and starts again, over and over. | [Read its logs](#a-service-keeps-restarting). |
| `stopped` | Somebody stopped it. | `ov stack start <service>` |
| `failed` | It ended with an error. | Read its logs. |
| `image unavailable` | The server cannot download it. | Check that the server reaches the internet. |

**2. Check the whole stack.** It names what is not ready:

```console
$ ov stack test
✓ openvidu-active    10.0.0.3   active
✗ 11/12 services ready    ov-livekit-server@10.0.0.3 (restarting)
ov: 1 of 2 check(s) failed
```

**3. Read the logs of the service that fails:**

```bash
ov stack logs livekit-server --tail 50
```

!!! info "Everything is `running`, but it does not work?"

    `status` and `test` look at the services. They do not see a problem **outside** them: a certificate that was not issued, a domain that points somewhere else or a closed port. Go to [The web page does not open](#the-web-page-does-not-open) or [There is no audio or video](#there-is-no-audio-or-video).

## The web page does not open { #the-web-page-does-not-open }

If the services are not `running`, see [A service keeps restarting](#a-service-keeps-restarting). If they are, check these in order.

**1. Does the domain point to your server?** This must print the public IP of the server, or of the load balancer on High Availability:

```bash
getent hosts openvidu.example.com
```

If it does not, fix the DNS record of the domain with your provider.

**2. Was the certificate issued?** This looks for errors in the proxy:

```bash
ov stack logs caddy-proxy --since 1h | grep '"level":"error"'
```

With a Let's Encrypt certificate that cannot be issued, you see `challenge failed` and the name of your domain:

```console
[caddy-proxy@10.0.0.3] {"level":"error",…,"msg":"challenge failed","identifier":"openvidu.example.com",…}
```

Let's Encrypt has to reach your server. Check that the domain points to it and that port `80/tcp` is open to the internet. Then restart the proxy, so it tries again:

```bash
ov stack restart caddy-proxy
```

Let's Encrypt does not work on High Availability: use your own certificate there. If you use your own certificate, it may have expired: see [how to know and renew it](how-to-guides/renew-certificate-and-license.md#the-certificate).

**3. Are the ports open?** See [how to check them](#check-the-ports), just below.

## There is no audio or video { #there-is-no-audio-or-video }

You can enter the room, but nobody sees or hears anybody, or it connects and drops. A **UDP** port is almost always closed.

### Check the ports { #check-the-ports }

This stops the stack for some seconds, because it is the only way to measure UDP. Do it when nobody is using it. The last part starts the stack again, whatever the result:

```bash
ov stack stop && ov stack check-ports; ov stack start
```

A port that does not arrive looks like this, with the way to fix it on the line `fix`:

```console
  ! 50000-60000/udp   dropped · perimeter
      …
      fix: open 50000-60000/udp from anyone in the firewall or security group in front of the node
```

- **`perimeter`**: something before the server blocks it. Open the port in the firewall of your cloud or your network.
- **`host-firewall`**: the server itself blocks it. `fix` is the command to run on the server.

`ov` never changes a firewall for you. If you run the check without stopping the stack, UDP ports say `inconclusive`: that is not an error, it means that they could not be measured.

If every port is open, the server may be using the wrong network interface: see [Verify the relay IP](how-to-guides/force-single-port.md#2-verify-the-relay-ip).

## A service keeps restarting { #a-service-keeps-restarting }

**1. Read its last lines.** The reason is usually there:

```console
$ ov stack logs livekit-server --tail 4
[ov-livekit-server@10.0.0.3] could not parse config: yaml: unmarshal errors:
[ov-livekit-server@10.0.0.3]   line 40: cannot unmarshal !!str `abc` into uint32
```

Here, line 40 of its file has a text where a number goes. `ov` checks that a file is well written before applying it, but it cannot know every value each service accepts.

**2. Undo the last change you made:**

- If you edited a file and kept a copy, upload the copy:

    ```bash
    ov stack config file apply livekit.backup.yaml --as livekit.yaml
    ```

- If you have no copy, open it and fix the line: `ov stack config file edit livekit.yaml`.

**3. Check that it works again:**

```bash
ov stack status --wait
ov stack test
```

If you did not change anything, look at the [space left on the disk](#the-disk-is-almost-full). On **PRO**, if several services restart at the same time, it can be [the license](how-to-guides/renew-certificate-and-license.md#the-license).

## The server does not answer { #the-server-does-not-answer }

`ov` cannot connect to the machine:

```console
$ ov stack status
the services could not be read: no node of the stack answered

HOST       ROLE     STATE
10.0.0.3   single   unreachable
warning: 10.0.0.3 could not be reached: … dial tcp 10.0.0.3:22: i/o timeout
```

1. Check in the console of your provider that the machine is on. If it is off, turn it on.
2. Check that you can connect with SSH from the same place: `ssh ubuntu@<server>`. If you cannot, look at the firewall (port `22/tcp`) and at the IP of the server, which may have changed.
3. When the machine is back, wait for OpenVidu with `ov stack status --wait`. On **COMMUNITY** it starts by itself with the machine.

## `ov` says there is no stack { #no-stack-in-this-directory }

```console
$ ov stack status
ov: no stack in this directory; create one with `ov stack deploy`, or point --dir at a stack directory
```

You are not in the stack's directory. Go to it (`cd my-stack`), or name it: `ov --dir ~/my-stack stack status`.

### I lost the directory { #i-lost-the-directory }

The stack keeps running without it. On a server of your own, this creates the directory again from the stack:

```bash
ov stack import my-stack --ssh ubuntu@<server> --ssh-key ~/.ssh/id_ed25519
cd my-stack
ov stack status
```

For a stack on a cloud, see the administration guide of your cloud, for example [AWS](single-node/aws/admin.md#operate-from-another-machine).

## A local stack does not start { #a-local-stack-does-not-start }

**Another program uses the port.** `ov` says which one, and how to close it:

```console
✗ some host ports OpenVidu needs are already in use:
    - 7880/tcp  in use by python3 (pid 878745) — stop it with: kill 878745
```

**You already have another local stack.** Only one can exist on a machine. The error names its directory and the command that removes it. That command deletes the stack, so read it before running it.

## The disk is almost full { #the-disk-is-almost-full }

`ov stack status` shows how full the disk is, and warns from 85%. When it is full, services fail and recordings are lost.

- **Delete the recordings you do not need**, from OpenVidu Meet or from your application. They are usually what takes the most space.
- **Make the disk bigger**, with your provider.
- **Keep the recordings outside the server**, in an [external S3](how-to-guides/external-s3.md).

## Ask for help { #ask-for-help }

If you are still stuck, ask in the [OpenVidu community](/support/). Include what you were doing, what you expected, and the output of these commands:

```bash
ov version
ov stack describe
ov stack status -v
ov stack test
ov stack logs --since 30m
```

Read the logs before sharing them: they can contain addresses, names of rooms or other data of yours. Never share `openvidu-stack.yml`: it has every password.
