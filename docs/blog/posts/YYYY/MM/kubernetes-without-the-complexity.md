---
title: "Providing a Kubernetes WebRTC deployment without the complexity"
draft: false
date:
  created: 2026-12-14
slug: kubernetes-without-the-complexity
description: Three ways to deploy a distributed app on Kubernetes, from raw manifests to Helm charts to a CLI that hides the cluster from the people who operate it.
cover_image: poster-light.webp
categories:
  - Technology
  - OpenVidu
tags:
  - Kubernetes
  - Helm
  - Docker
  - DevOps
  - Self-hosted
  - High availability
authors:
  - carlosRuiz
---

# Providing a Kubernetes WebRTC deployment without the complexity

![Providing a Kubernetes WebRTC deployment without the complexity](/assets/images/blog/YYYY/MM/kubernetes-without-the-complexity/poster-light.webp#only-light){ .round-corners }
![Providing a Kubernetes WebRTC deployment without the complexity](/assets/images/blog/YYYY/MM/kubernetes-without-the-complexity/poster-dark.webp#only-dark){ .round-corners }

Kubernetes has become the standard for cloud infrastructure and application deployment. It is widely adopted and production-ready in many organizations, but it does not come for free: it brings its own complexities and a steep learning curve, especially when deploying WebRTC.

Poor TURN network configuration, internal service-to-service media traffic routing over the public internet, and load balancers are just a few of the moving parts that can add complexity to your application and even increase production costs.

One of our main goals at OpenVidu is to simplify deployments and operations. We want a cluster that self-heals and provides an optimal WebRTC configuration, without requiring you to learn or deal with Kubernetes terminology.

In this blog post, we will discuss the two most common ways to deploy web applications on Kubernetes, their pros and cons, and a third approach, the one we are building so you can get the best of both OpenVidu and Kubernetes. It is still in development and has not been released yet.

<!-- more -->

## Kubernetes trade-offs

The happy path in Kubernetes is always the same: you have a cluster with a reconciliation mechanism where you simply declare the desired state, and the cluster automatically adjusts itself to match it. When a container crashes, it comes back and traffic always goes to the container it needs to go to. When a node disappears, the work is moved to another one, secrets are versioned and everything is an object.

It sounds simple, right? But things get much more complex once you add more variables to the mix. Before executing the first `kubectl apply`, you already have to have a cluster ready, a network plugin to choose, storage providers, certificates... So your application then becomes another abstraction layer and you start to enter the world of Pods, Deployments, StatefulSets, Services. Any error and you need to dig into it and analyze dozens of possible causes, most of them not related to your business logic.

If you also add WebRTC, it can become exponentially harder. A simple CRUD or web application is happy behind a service and a load balancer. When you are dealing with media servers, which have state and need a wide range of reachable UDP ports, it is not. Also, to keep things efficient, it is usually recommended to use a range of ports for WebRTC and this breaks the network logic. Also, sessions require a scale-in process, which involves waiting for rooms to end. You can't just remove a node with rooms while people are still talking through it, which is [a problem we have written about before](/blog/posts/2026/05/scale-in-problem-in-videoconferences.md).

The question is: how much complexity can we abstract away to offer the best experience without unnecessary overhead? The three approaches below are essentially different answers to who manages what:

![Three ways to ship an app on Kubernetes and what each one leaves to the operator: with manifests by hand the vendor ships only the images, with a Helm chart the operator still brings the cluster, with a CLI on top, the option OpenVidu chose, everything is shipped by the vendor](/assets/images/blog/YYYY/MM/kubernetes-without-the-complexity/three-ways-light.svg#only-light){ loading=lazy }
![Three ways to ship an app on Kubernetes and what each one leaves to the operator: with manifests by hand the vendor ships only the images, with a Helm chart the operator still brings the cluster, with a CLI on top, the option OpenVidu chose, everything is shipped by the vendor](/assets/images/blog/YYYY/MM/kubernetes-without-the-complexity/three-ways-dark.svg#only-dark){ loading=lazy }

## 1. Docker images and manifests written by hand

This is what most vendors offering self-hosted software distribute: a Docker image and a Compose file. Compose files are usually short and read like a high-level description of the application:

```yaml
services:
  api:
    image: example/api:1.4.0
    environment:
      REDIS_URL: redis://redis:6379
    ports:
      - "8080:8080"
  redis:
    image: redis:7
```

When you translate that into Kubernetes, environment variables move into ConfigMaps or Secrets, storage requires PersistentVolumeClaims, and you also need labels so Services know how to route traffic to the right Pods.

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: api
spec:
  replicas: 2
  selector:
    matchLabels:
      app: api
  template:
    metadata:
      labels:
        app: api
    spec:
      containers:
        - name: api
          image: example/api:1.4.0
          env:
            - name: REDIS_URL
              value: redis://redis:6379
          ports:
            - containerPort: 8080
---
apiVersion: v1
kind: Service
metadata:
  name: api
spec:
  selector:
    app: api
  ports:
    - port: 8080
      targetPort: 8080
```

The Compose file was nine lines for the whole app. This is more than thirty for just one of its two containers, and it has no storage or TLS yet.

The problem with this approach and with conversion tools like Kompose starts when the vendor keeps publishing new images and updating their Compose file. What do you update, and how? Are the environment variables still compatible? Did the vendor add a new service or change existing behavior? Simply bumping the image tag is usually not enough, and keeping your manifests in sync can quickly become a nightmare.

Writing manifests by hand may work for teams deploying their own applications, but what happens when external users have to deploy your software?

## 2. A Helm chart that ships with the app

The alternative is to use [Helm :fontawesome-solid-external-link:{.external-link-icon}](https://helm.sh/){:target="_blank"}. At that point the manifests are templates, so you do not need to worry about them and only take care of the variables in `values.yaml`, and the whole thing gets a version number.

The operator can handle this much better:

```bash
helm install myapp example/myapp --namespace myapp --create-namespace -f my-values.yaml
helm upgrade myapp example/myapp --namespace myapp -f my-values.yaml
helm rollback myapp 1 --namespace myapp
```

For many products, this is the right place to stop. How the pieces connect is now the vendor's responsibility, and it is tested by them. Upgrading is also easier, and so is rolling back to the previous revision, which is a clear improvement.

But is this enough for someone who does not fully understand Kubernetes?

1. You need a cluster up and running, with a way to access it from the internet. So you still need an operator.
2. The operator needs to understand `kubectl` and `helm`, and understand what happened when a Pod is `Pending`.
3. Somebody has to understand the `values.yaml`, and sometimes the project is so complex that the `values.yaml` is very large.
4. You have no visibility of what happens outside the cluster. A chart is not able to recognize what firewall rules or UDP ports you need, so you need to find out yourself or dig through extensive documentation.

So there is still room to improve the operations experience.

## 3. One CLI to rule them all

The approach we chose is to build a CLI: a program that knows how to do everything the chart doesn't cover. It also hides installing Kubernetes and the chart on the servers, and serves as the only way to operate the cluster. There is still a chart and Kubernetes inside the box, but what you see from the outside is just OpenVidu vocabulary.

This idea is not new. Vendors of self-hosted software have been bundling a lightweight Kubernetes distribution in their installers for a while, but it is the right fit for OpenVidu. We call it the OpenVidu CLI (`ov` in the terminal). This also works really well with AI agents. Because it is a CLI, agents can easily explore the available commands and run them on their own.

Under the hood, OpenVidu Pro runs on Kubernetes. The CLI installs [k3s :fontawesome-solid-external-link:{.external-link-icon}](https://k3s.io/){:target="_blank"} on every node and then deploys our chart, which travels inside the binary, so you never have to install `helm` or `kubectl` yourself.

OpenVidu Community stays on Docker Compose, deployed and operated with the same CLI and the same commands, though with a more limited feature set.

Everything speaks OpenVidu's own vocabulary. You deploy a *stack* made of *nodes* (*master* and *media nodes*) and turn modules on and off: *v2compatibility*, *the Meet app* and *observability*. You don't have to mention services like Redis or MongoDB; they are enabled or disabled automatically when a module needs them. The underlying details appear only with options like `-v` or `--debug`.

## What it looks like in practice

!!! warning "The OpenVidu CLI is still in development"
    Everything in this section is from a development version. It has not been released yet, and commands, flags and output may change before the release.

Let's see how to deploy an Elastic cluster, which is one master node plus as many media nodes as you need, on plain Linux servers with nothing installed (some outputs are shortened).

![The Elastic deployment built in this walkthrough: the OpenVidu CLI on your machine deploys the master node and joins the media node over the admin ports, the nodes talk to each other over the internal ports, and users reach both nodes over the public ports](/assets/images/blog/YYYY/MM/kubernetes-without-the-complexity/elastic-topology-light.svg#only-light){ loading=lazy }
![The Elastic deployment built in this walkthrough: the OpenVidu CLI on your machine deploys the master node and joins the media node over the admin ports, the nodes talk to each other over the internal ports, and users reach both nodes over the public ports](/assets/images/blog/YYYY/MM/kubernetes-without-the-complexity/elastic-topology-dark.svg#only-dark){ loading=lazy }

### The first node

```console
$ mkdir video && cd video
$ ov stack deploy prod --edition pro --environment on-premises --deployment-type elastic \
    --ssh ubuntu@10.5.0.3 --ssh-key ~/.ssh/id_ed25519 \
    --openvidu-pro-license <your-license> \
    --domain-name video.example.com --certificate-type letsencrypt \
    --mode auto

▶ Check the inbound ports…
   · bind the ports on the node and probe them from here (nothing is installed yet, so UDP is verifiable)
       Ports of 10.5.0.3 (master node of an elastic stack)
       PORT      SCOPE   LEVEL        STATE  TO OPEN
       443/tcp   public  required     open
       80/tcp    public  recommended  open
       6443/tcp  admin   required     open
       22/tcp    admin   required     open
   ✓ Check the inbound ports

▶ Install the OpenVidu node agent…
   ✓ Install the OpenVidu node agent

▶ Deploy OpenVidu…
   · write the stack values (domain, TLS, modules, credentials)
   · install OpenVidu (reusing the existing credentials on a redeploy)
   ✓ Deploy OpenVidu

✔ deploy completed.
```

Everything was checked and installed: ports, k3s, and the entire master node, with nothing installed beforehand. With the port check, we know the installation is going to work properly. It checks TCP and UDP. Why before? Because `ov` is the one listening, so a UDP port that doesn't answer can only be a firewall dropping it. After that, the real services take over those ports.

And `Install the OpenVidu node agent`? That is Kubernetes going onto a completely clean machine.

### More nodes

```console
$ ov stack join --ssh ubuntu@10.5.0.7 --as media
→ reading the join address and token from 10.5.0.3
→ checking the ports of 10.5.0.7 from here and from the stack's masters
  Ports of 10.5.0.7 (media node of an elastic stack)
  PORT                  SCOPE     LEVEL        STATE  TO OPEN
  443/udp               public    recommended  open
  50000-60000/udp       public    recommended  open
  7881/tcp              public    recommended  open
  22/tcp                admin     required     open
  10250/tcp ← 10.5.0.3  internal  required     open   (only from 10.5.0.3)
  8472/udp ← 10.5.0.3   internal  required     open   (only from 10.5.0.3)

✔ 10.5.0.7 joined the stack as a media node.
```

In a standard k8s cluster, you know that you need to get a token from the control plane, install the same version of Kubernetes on the new machine, pass the address and token, label the node, and pray for no errors. Here, the SSH connection is directly used to read from the master node, so the user simply needs SSH access to add new nodes to the cluster.

Also, the port table has a new kind of row: internal ports, which are simply needed between the master nodes and media nodes. They are checked from the master node so the check is handled properly.

High Availability is the same kind of deployment, just with three more servers joined with `--as master`, making four masters in total.

### Changing things while it runs

```console
$ ov stack module ls
MODULE            ENABLED   REQUIRES
egress            yes       redis, minio
ingress           yes       redis
dashboard         yes       redis, mongodb
meet              yes       egress, redis, mongodb, minio
observability     yes       -
v2compatibility   yes       redis
data services (derived from the module selection): redis=yes  mongodb=yes  minio=yes
```

```bash
ov stack module rm observability                              # turn a feature off on the running stack
ov stack config set domain-name=video.example.org --dry-run   # what would this change restart?
ov stack update --dry-run                                     # the plan of an upgrade
```

Each of those commands ends up as `helm upgrade` in the deployment, but what you read is a diff of the configuration and a `restart:` line with the services that are going to be restarted. This is very useful to know when something impacts multiple services. For example, the domain name is very cross-cutting: it restarts the proxy, the media server and Meet, among others, and it can end ongoing rooms and recordings. It is better to learn that from a dry run than from a production deployment going down.

An update works in the same way, with something extra. As every release of the CLI deploys the same release of OpenVidu, updating it means running `ov stack update` with the new binary. This backs up the configuration, runs the upgrade and waits until everything is ready. If the upgrade fails, it simply rolls back the configuration to the revision that was previously running.

### Taking a node out

```console
$ sudo ov stack leave --this-node --drain --uninstall
⏳ draining ov-local-10-5-0-8: no new rooms come here; waiting, with no time limit, for the ones it holds
  still serving after 0s: ov-egress ov-ingress ov-livekit-server
✔ ov-local-10-5-0-8 has no sessions left.
✔ this machine left the stack.
```

This is where a simple Kubernetes command can fail with OpenVidu. Kubernetes can drain a node too, but the idea of draining is to evict the Pods and start them somewhere else. For a media server that means cutting every room on that node and disrupting the service. The `leave` command stops sending new rooms to the node and then waits, without time limits, until the rooms, recordings and ingests it still holds have ended.

## Where the abstraction ends

This does not mean Kubernetes is 100% hidden. It is hidden by default so users can manage the cluster more intuitively, but there are ways to see the internals.

`-v` and `--debug` show the stack's helpers, the engine's own names, and the commands being run. `--mode assisted` runs nothing. It just prints the whole deployment as a runbook of commands and files for you so you can apply it yourself.

With the `assisted` mode you can also review what the tool would do to a server, so operators can see what is going on. Also, every Pro stack has a file called `cluster-overrides.yaml`, empty by default, where you can adapt whatever you need that the environment defaults don't cover. For example:

- Add an extra environment variable for one service
- Add a Helm value
- Add a patch on a Kubernetes object

This allows full flexibility with the convenience of the OpenVidu CLI.

The complexity is still there, and now it is ours. Every path a user can take through those commands, on five clouds and on bare servers, is something we have to test. We do it on clusters of simulated machines that fit on a laptop, the same approach we described in [this post](/blog/posts/2026/10/chaos-testing-openvidu-clusters-in-a-laptop.md), but also in all cloud environments so the experience is smooth and well tested.

## Which one should you ship?

| | Manifests by hand | Helm chart | CLI on top |
|---|---|---|---|
| Who writes the Kubernetes objects | The operator | OpenVidu | OpenVidu |
| Who brings the cluster | The operator | The operator | The OpenVidu CLI |
| What the operator has to know | Kubernetes and the app's internals | Kubernetes | The OpenVidu CLI |
| Upgrades | Translate every release again | `helm upgrade` | One command, rolled back if it fails |
| Good for | Your own apps, with a platform team | Customers who already run clusters | Customers who just want the app |

The OpenVidu CLI is not released yet, but it is coming soon.

What you can deploy today are our current-generation deployments.

Take a look at the deployment that fits you: [Single Node, Elastic, or High Availability](/docs/self-hosting/deployment-types.md). If you simply want to test OpenVidu locally, there is a [local deployment](/docs/self-hosting/local.md) with Docker Compose.
