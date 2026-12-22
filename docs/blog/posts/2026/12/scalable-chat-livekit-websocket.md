---
title: 'Scaling chat in OpenVidu Meet: three transport strategies with LiveKit'
draft: false
date:
  created: 2026-12-22
slug: scalable-chat-livekit-websocket
description: >-
  How OpenVidu Meet saves every chat message of a LiveKit meeting across
  replicas, the three designs we measured and why a WebSocket copy won.
cover_image: poster-light.png
categories:
  - OpenVidu Meet
  - Research
tags:
  - WebRTC
  - LiveKit
  - Chat
  - Data channels
  - WebSocket
  - Node.js
  - MongoDB
  - Benchmarks
authors:
  - csantosm
page_features:
  - lazyvideo
---

# Scaling chat in OpenVidu Meet: evaluating three transport strategies with LiveKit

![The three strategies for saving the chat of an OpenVidu Meet meeting: a REST call per message, a Hidden Participant that Meet joins to each meeting, and a copy over a WebSocket](/assets/images/blog/2026/12/scalable-chat-livekit-websocket/poster-light.png#only-light "Three strategies for saving the chat"){ .round-corners }
![The three strategies for saving the chat of an OpenVidu Meet meeting: a REST call per message, a Hidden Participant that Meet joins to each meeting, and a copy over a WebSocket](/assets/images/blog/2026/12/scalable-chat-livekit-websocket/poster-dark.png#only-dark "Three strategies for saving the chat"){ .round-corners }

Implementing a chat looks simple until it has to scale and survive failures in a high-availability deployment. In this post we explain the three strategies we considered to save the chat of every meeting in <a href="/meet/">OpenVidu Meet</a> 3.11, problems and solutions we found along the way, the results of our benchmarks and the one we implemented.

<!-- more -->

## How OpenVidu Meet builds on LiveKit

OpenVidu Meet is a finished videoconferencing application built on [LiveKit :fontawesome-solid-external-link:{.external-link-icon}](https://livekit.io){:target="_blank"}, the open source WebRTC framework. LiveKit carries everything live: audio, video and the chat, which travels between browsers through its data channels.



![OpenVidu Meet on LiveKit: participants exchange audio, video and chat with LiveKit over WebRTC, joining with a token Meet signs for them, and use Meet's REST API; the Meet backend manages rooms, participants and recordings through LiveKit's server API, receives its webhooks, and stores rooms, users and recordings in MongoDB, Redis and storage](/assets/images/blog/2026/12/scalable-chat-livekit-websocket/meet-on-livekit-light.png#only-light){ .round-corners loading=lazy }
![OpenVidu Meet on LiveKit: participants exchange audio, video and chat with LiveKit over WebRTC, joining with a token Meet signs for them, and use Meet's REST API; the Meet backend manages rooms, participants and recordings through LiveKit's server API, receives its webhooks, and stores rooms, users and recordings in MongoDB, Redis and storage](/assets/images/blog/2026/12/scalable-chat-livekit-websocket/meet-on-livekit-dark.png#only-dark){ .round-corners loading=lazy }

Meet handles everything around the media: rooms, roles and permissions, recordings, and a REST API and webhooks for integrators who embed it. Its backend is stateless, so it can run many replicas behind a load balancer, with its state in MongoDB and Redis.

Until now, the chat messages were only stored in the browser's memory and not persisted. Saving the chat means getting every message from that live path into the backend's database.

## What we set out to achieve

- **History for latecomers.** Whoever joins a meeting sees the conversation so far.
- **No lost messages.** Not on a page reload, not when a server dies.
- **Horizontal scale.** It works with any number of Meet replicas.
- **Instant live chat.** Saving never slows down delivery between participants.
- **Same security.** Chat permissions and end-to-end encryption still hold.

## Three strategies we considered

All three rely on LiveKit for live delivery. What sets them apart is how each server receives its copy of a message, persists it, and acknowledges it back to the sender.

<a class="glightbox" href="/assets/videos/blog/2026/12/scalable-chat-livekit-websocket/chat-strategies.mp4" data-type="video"><video class="round-corners lazy-video" src="/assets/videos/blog/2026/12/scalable-chat-livekit-websocket/chat-strategies.mp4" preload="none" muted playsinline loop></video></a>

Before measuring anything, this is what we expected from each one on paper:

| | REST call per message | Hidden Participant | WebSocket |
|---|---|---|---|
| What we expected to be good | the simplest to build; any replica answers any request | the backend receives the chat over the same data channel the participants use; LiveKit enforces the permissions; the server stores exactly what was delivered | one small message on a socket that is already open; any replica stores any message; nothing to hold per meeting |

!!! info "How we measured"
    - **One laptop for everything**: an AMD Ryzen 7 5700U (8 cores, 16 threads) running the [OpenVidu local deployment](/docs/self-hosting/local.md) (LiveKit 1.13.7), MongoDB, Redis and Meet 3.11 on Node.js 24.
    - **Simulated participants**: Node.js processes with `@livekit/rtc-node` sending chat exactly as the Meet web app does, without audio or video.
    - **What we read**: the backend's CPU, memory and event loop delay, and how long each message took to be confirmed as saved.
    - **Read the shape, not the absolute values**: everything shared the same 8 cores.

## Strategy 1: REST call per message

**We discarded the REST call before building it.** Every message anyone types would become a request to Meet's REST API, the same API integrators and the web app depend on, and each one would wait for a full HTTP request before being confirmed. To check it, we measured a minimal prototype, with 40 meetings of 5 people saving their chat through it while we called four endpoints of the same API:

![Time within which 99% of the calls to four Meet REST API endpoints are answered while the same API saves the chat: about 10 to 30 ms with no chat, 70 to 120 ms at 200 messages per second and 13 to 16 seconds at 500](/assets/images/blog/2026/12/scalable-chat-livekit-websocket/rest-api-p99-light.svg#only-light){ loading=lazy }
![Time within which 99% of the calls to four Meet REST API endpoints are answered while the same API saves the chat: about 10 to 30 ms with no chat, 70 to 120 ms at 200 messages per second and 13 to 16 seconds at 500](/assets/images/blog/2026/12/scalable-chat-livekit-websocket/rest-api-p99-dark.svg#only-dark){ loading=lazy }

Up to 50 messages per second the API barely notices. At 200, most endpoints are already about 10 times slower. At 500, a call that took 8 ms takes 14 seconds, and confirming a chat message takes 30. The cost is not the write but the check: a request carries no state, so each one verifies the token and asks LiveKit for the room and the participant again before storing the message.

## Strategy 2: Hidden Participant

This strategy turns the backend into another participant in the meeting. For each meeting that saves its chat, one Meet replica joins the LiveKit room with LiveKit's Node SDK ([`@livekit/rtc-node` :fontawesome-solid-external-link:{.external-link-icon}](https://github.com/livekit/node-sdks){:target="_blank"}) as a participant nobody sees, which only listens for chat messages.

<a class="glightbox" href="/assets/videos/blog/2026/12/scalable-chat-livekit-websocket/chat-strategy-hidden-participant.mp4" data-type="video"><video class="round-corners lazy-video" src="/assets/videos/blog/2026/12/scalable-chat-livekit-websocket/chat-strategy-hidden-participant.mp4" preload="none" muted playsinline loop></video></a>

Browsers add it to the recipients of their chat messages, so LiveKit's data channels forward it a copy of each one, with LiveKit's permissions applied. The replica stores the message in MongoDB and confirms it to the sender.

!!! info "How is the replica selected?"
    The Hidden Participant is created by the replica that receives LiveKit's webhook for the meeting. Selection is based on webhook delivery, not on how busy each replica is.


### How many meetings one replica can save

Each saved meeting costs the backend one WebRTC connection, whatever its chat traffic. In our tests, with 10 to 200 meetings of two people, each sending one message every 5 seconds, we identified a performance bottleneck in `@livekit/rtc-node` 1.2.3, which became noticeable between 50 and 100 meetings: at 100, 67 of the 100 Hidden Participants could not even finish joining.

Digging deeper, we traced much of the overhead to internal logs being forwarded to JavaScript for every room, even when they weren't needed. Disabling this forwarding significantly reduced CPU usage in our tests.

We contributed the improvements upstream to help the LiveKit community:

- [livekit/node-sdks#793 :fontawesome-solid-external-link:{.external-link-icon}](https://github.com/livekit/node-sdks/pull/793){:target="_blank"} — avoids unnecessary log forwarding.
- [livekit/node-sdks#792 :fontawesome-solid-external-link:{.external-link-icon}](https://github.com/livekit/node-sdks/pull/792){:target="_blank"} — improves performance when joining and leaving thousands of rooms.


![Backend CPU while saving the chat of 10, 50, 100 and 200 meetings: with rtc-node as published it reaches 1.3 cores at 100 meetings; with the log capture off it stays at 0.4 cores for 100 meetings and 0.95 for 200](/assets/images/blog/2026/12/scalable-chat-livekit-websocket/e1-cpu-light.svg#only-light){ loading=lazy }
![Backend CPU while saving the chat of 10, 50, 100 and 200 meetings: with rtc-node as published it reaches 1.3 cores at 100 meetings; with the log capture off it stays at 0.4 cores for 100 meetings and 0.95 for 200](/assets/images/blog/2026/12/scalable-chat-livekit-websocket/e1-cpu-dark.svg#only-dark){ loading=lazy }

### Where it hit its limits

Even with the patch, three things kept counting against it. The numbers are in [Comparing both](#comparing-both).

- **Every meeting costs a connection.** Each saved meeting holds a WebRTC connection on one replica's single event loop, whether anyone writes or not, and needs a network path from Meet to the media server.

- **A media server restart could interrupt chat persistence.** The Hidden Participant could reconnect before the other participants, causing LiveKit to rebuild the room without Meet's settings. Handling this required additional lifecycle logic.

- **A crashed replica cannot be replaced immediately.** Its Hidden Participants disappear without notice, so another replica must wait for LiveKit to detect their departure before taking over.

## Strategy 3: WebSocket

Live delivery stays as it was: each browser also sends a copy of every message it writes, `{ messageId, text }`, over Meet's realtime WebSocket to one replica, which stores it and answers with the message id on the same socket. Nothing else happens per message:

<a class="glightbox" href="/assets/videos/blog/2026/12/scalable-chat-livekit-websocket/chat-strategy-websocket.mp4" data-type="video"><video class="round-corners lazy-video" src="/assets/videos/blog/2026/12/scalable-chat-livekit-websocket/chat-strategy-websocket.mp4" preload="none" muted playsinline loop></video></a>


- **Checked on connection.** The replica validates the participant's token, permissions, LiveKit presence and meeting settings once when the socket opens. Messages only require a database write.
- **Revoked when needed.** Kicks, permission changes, departures and meeting endings close affected sockets.
- **Opened on demand.** Read-only participants use no server resources. Unresponsive sockets are reopened after 5 seconds.
- **Rate-limited per sender.** Each replica allows 5 messages per second, with bursts of up to 20. Excess messages aren't acknowledged, so the browser retries them later.

There is no Redis on the path of a message and no room affinity: any replica stores any message, and MongoDB is the only state they share for it. Encrypted rooms send no copy.

### Where it hit its limits

It has limits too:

- **The write is the limit, not the meeting.** An open meeting costs nothing until someone writes, so what saturates a replica is the messages it stores in MongoDB.
- **A dead replica is replaced by the next reconnection.** Its sockets close, the browsers reconnect through the load balancer to another replica and resend what was not confirmed; there is nothing to take over.
- **It asks more of the edge.** Every participant who writes holds one more connection to Meet and the load balancer has to carry WebSockets. Many participants behind one address reconnecting at once may hit its API rate limit and retry with backoff.

<a class="glightbox" href="/assets/videos/blog/2026/12/scalable-chat-livekit-websocket/chat-failover.mp4" data-type="video"><video class="round-corners lazy-video" src="/assets/videos/blog/2026/12/scalable-chat-livekit-websocket/chat-failover.mp4" preload="none" muted playsinline loop></video></a>

## Comparing both

We built the Hidden Participant and the WebSocket, hardened and optimized both the same way, and measured them side by side: under load, with many meetings and when a replica dies.

Both rely on the same three pieces to lose nothing, with no message queue:

1. **An id per message.** The browser gives each message a UUID. MongoDB has a unique index on room, sender and message id and the server stores with an upsert, so a message stored twice is stored once and the integrator's `chatMessageReceived` webhook is sent at most once.
2. **A confirmation.** Once the message is in MongoDB, the server confirms its id to the sender. A failed write confirms nothing.
3. **A resend buffer in the browser.** Each browser keeps its unconfirmed messages in order, one on its way at a time, and sends it again every 5 seconds until it is confirmed.

Under load, a replica writes together the messages that arrive while its previous write is in flight, without waiting to form a group.

### How many meetings can one replica save?

One replica can save chat from around 300 meetings using the Hidden Participant approach, compared with about 1,000 using the WebSocket approach, before more than 1 in 100 messages takes over a second to save.

![Meetings of two that one replica can save before 1 in 100 messages takes over a second to be saved: 300 with the Hidden Participant, 1,000 with the WebSocket](/assets/images/blog/2026/12/scalable-chat-livekit-websocket/capacity-light.svg#only-light){ loading=lazy }
![Meetings of two that one replica can save before 1 in 100 messages takes over a second to be saved: 300 with the Hidden Participant, 1,000 with the WebSocket](/assets/images/blog/2026/12/scalable-chat-livekit-websocket/capacity-dark.svg#only-dark){ loading=lazy }

The Hidden Participant was consistent across three runs: at 400 meetings its event loop saturated and only 28% of messages were saved within the run. The WebSocket figure ranges from about 800 to 1,000: two runs kept 99% of messages within a second at 1,000 meetings and the third crossed the threshold there. At 1,500, the laptop generating the load was the bottleneck.

**The Hidden Participant pays for every meeting it joins, the WebSocket only for the messages it writes**: at 300 meetings the Hidden Participant used 1 CPU core and 900 MB, at 1,000 meetings the WebSocket 0.45 cores and 370 MB.

![CPU, memory and the time within which 99% of messages are saved of one replica saving the chat of 10 to 1,000 meetings of two: the Hidden Participant reaches 1.4 cores, 1.1 GB and over a minute at 400 meetings; the WebSocket 0.45 cores, 370 MB and 0.8 seconds at 1,000](/assets/images/blog/2026/12/scalable-chat-livekit-websocket/saturation-light.svg#only-light){ loading=lazy }
![CPU, memory and the time within which 99% of messages are saved of one replica saving the chat of 10 to 1,000 meetings of two: the Hidden Participant reaches 1.4 cores, 1.1 GB and over a minute at 400 meetings; the WebSocket 0.45 cores, 370 MB and 0.8 seconds at 1,000](/assets/images/blog/2026/12/scalable-chat-livekit-websocket/saturation-dark.svg#only-dark){ loading=lazy }

### Throughput: half the CPU at every rate

![Meet replica CPU while saving the chat of 40 meetings of 5: the WebSocket uses 0.21, 0.55 and 0.83 cores at 50, 200 and 500 messages per second; the Hidden Participant 0.42, 1.15 and 1.73, with its event loop 99% busy at 500](/assets/images/blog/2026/12/scalable-chat-livekit-websocket/cpu-transports-light.svg#only-light){ loading=lazy }
![Meet replica CPU while saving the chat of 40 meetings of 5: the WebSocket uses 0.21, 0.55 and 0.83 cores at 50, 200 and 500 messages per second; the Hidden Participant 0.42, 1.15 and 1.73, with its event loop 99% busy at 500](/assets/images/blog/2026/12/scalable-chat-livekit-websocket/cpu-transports-dark.svg#only-dark){ loading=lazy }

![Time within which 99% of messages are confirmed as saved: the WebSocket takes 10, 16 and 30 ms at 50, 200 and 500 messages per second; the Hidden Participant 18 ms, 46 ms and 1.2 seconds](/assets/images/blog/2026/12/scalable-chat-livekit-websocket/confirm-p99-light.svg#only-light){ loading=lazy }
![Time within which 99% of messages are confirmed as saved: the WebSocket takes 10, 16 and 30 ms at 50, 200 and 500 messages per second; the Hidden Participant 18 ms, 46 ms and 1.2 seconds](/assets/images/blog/2026/12/scalable-chat-livekit-websocket/confirm-p99-dark.svg#only-dark){ loading=lazy }

| Messages/s | Hidden Participant CPU | Half / 99% saved within | WebSocket CPU | Half / 99% saved within |
|---|---|---|---|---|
| 50 | 0.42 cores | 7 ms / 18 ms | 0.21 cores | 4 ms / 10 ms |
| 200 | 1.15 cores | 14 ms / 46 ms | 0.55 cores | 5 ms / 16 ms |
| 500 | 1.73 cores, loop 99% busy | 0.2 s / 1.2 s | 0.83 cores | 12 ms / 30 ms |

Both confirmed every message. At 500 messages per second, the Hidden Participant's saturated replica varied between runs, with a median confirmation time of 0.2 to 2.9 seconds.

### Impact on the REST API

Neither of the two strategies sends chat messages through Meet's REST API, but both save them in the same Node.js process that serves it. We called the same four endpoints as in the REST prototype while each strategy saved the chat of 40 meetings of 5. With the WebSocket, every endpoint answered within 18 ms at every rate, independent of the chat traffic. With the Hidden Participant, they took 0.3 to 0.86 seconds at 500 messages per second, once its replica was saturated.

![Time within which 99% of GET /rooms/{roomId} calls are answered while the same replica saves 0 to 500 chat messages per second: with the Hidden Participant it goes from 8 ms to 30 ms at 200 and 0.77 seconds at 500; with the WebSocket it stays between 8 and 12 ms](/assets/images/blog/2026/12/scalable-chat-livekit-websocket/api-impact-light.svg#only-light){ loading=lazy }
![Time within which 99% of GET /rooms/{roomId} calls are answered while the same replica saves 0 to 500 chat messages per second: with the Hidden Participant it goes from 8 ms to 30 ms at 200 and 0.77 seconds at 500; with the WebSocket it stays between 8 and 12 ms](/assets/images/blog/2026/12/scalable-chat-livekit-websocket/api-impact-dark.svg#only-dark){ loading=lazy }

### What the whole system pays

The Hidden Participant also loads LiveKit: with two replicas saving 40 messages per second, LiveKit's CPU doubled, while MongoDB's stayed the same because both strategies write the same messages.

![CPU of the whole system with two Meet replicas saving 40 messages per second: with the Hidden Participant the Meet replicas use 0.32 cores, LiveKit 0.25, MongoDB 0.09 and Redis 0.02; with the WebSocket the replicas use 0.13, LiveKit 0.12, MongoDB 0.09 and Redis 0.01](/assets/images/blog/2026/12/scalable-chat-livekit-websocket/system-cpu-light.svg#only-light){ loading=lazy }
![CPU of the whole system with two Meet replicas saving 40 messages per second: with the Hidden Participant the Meet replicas use 0.32 cores, LiveKit 0.25, MongoDB 0.09 and Redis 0.02; with the WebSocket the replicas use 0.13, LiveKit 0.12, MongoDB 0.09 and Redis 0.01](/assets/images/blog/2026/12/scalable-chat-livekit-websocket/system-cpu-dark.svg#only-dark){ loading=lazy }

### Idle meetings and floods

- **Idle meetings cost the WebSocket almost nothing.** It opens a connection only when the first message arrives. As a result, 200 idle meetings with two participants use just 0.01 CPU cores and 200 MB of memory. The Hidden Participant maintains a LiveKit connection from the start of each meeting, using 0.12 cores and 520 MB for the same 200 idle meetings.

- **A flood mostly affects the client sending it.** A client sending 1,000 messages per second got about 300 of them stored with either strategy, and every other message was confirmed. Rejecting the excess cost 0.07 CPU cores with the WebSocket and 1.41 with the Hidden Participant, which must receive and read every message LiveKit forwards to it.

![Meet replica CPU with 200 idle meetings of two (Hidden Participant 0.12 cores, WebSocket 0.01) and while refusing one client that sends 1,000 messages per second (Hidden Participant 1.41 cores, WebSocket 0.07)](/assets/images/blog/2026/12/scalable-chat-livekit-websocket/extremes-light.svg#only-light){ loading=lazy }
![Meet replica CPU with 200 idle meetings of two (Hidden Participant 0.12 cores, WebSocket 0.01) and while refusing one client that sends 1,000 messages per second (Hidden Participant 1.41 cores, WebSocket 0.07)](/assets/images/blog/2026/12/scalable-chat-livekit-websocket/extremes-dark.svg#only-dark){ loading=lazy }

### When a replica dies

The chaos tests showed no message loss or duplication with either strategy when a replica was killed, stopped or frozen, the network was interrupted or reset, or Redis or MongoDB were paused or restarted.

Both strategies also recovered from LiveKit restarts, but differently. The WebSocket passed every test without joining the meeting. With the Hidden Participant, after the lifecycle fix, chat persistence resumed about 23 seconds after LiveKit came back.

The biggest difference appeared when a replica crashed. We tracked this scenario second by second in the final test: 40 participants across 20 meetings, each sending one message per second. One of the two replicas was killed 30 seconds into the test, affecting 20 of the 40 senders shown in the charts.

![Unconfirmed messages of the senders served by the killed replica, on a log scale: with the WebSocket at most 17 messages wait and all are saved 1.3 seconds after the failure; with the Hidden Participant the backlog grows to about 400 messages in 20 seconds and is saved in steps until 31 seconds after the failure](/assets/images/blog/2026/12/scalable-chat-livekit-websocket/failover-backlog-light.svg#only-light){ loading=lazy }
![Unconfirmed messages of the senders served by the killed replica, on a log scale: with the WebSocket at most 17 messages wait and all are saved 1.3 seconds after the failure; with the Hidden Participant the backlog grows to about 400 messages in 20 seconds and is saved in steps until 31 seconds after the failure](/assets/images/blog/2026/12/scalable-chat-livekit-websocket/failover-backlog-dark.svg#only-dark){ loading=lazy }

![CPU of the surviving replica, 2-second mean: with the WebSocket it stays near 0.1 cores, with a brief rise to 0.2 as the sockets reconnect; with the Hidden Participant it peaks at 0.4 to 0.6 cores three times, 5 seconds apart, while it saves the backlog and settles at 0.23 cores](/assets/images/blog/2026/12/scalable-chat-livekit-websocket/failover-cpu-light.svg#only-light){ loading=lazy }
![CPU of the surviving replica, 2-second mean: with the WebSocket it stays near 0.1 cores, with a brief rise to 0.2 as the sockets reconnect; with the Hidden Participant it peaks at 0.4 to 0.6 cores three times, 5 seconds apart, while it saves the backlog and settles at 0.23 cores](/assets/images/blog/2026/12/scalable-chat-livekit-websocket/failover-cpu-dark.svg#only-dark){ loading=lazy }

![Memory of the surviving replica: with the WebSocket it goes from about 180 MB to 195 MB; with the Hidden Participant from about 305 MB to 425 MB as it joins the meetings of the dead replica](/assets/images/blog/2026/12/scalable-chat-livekit-websocket/failover-memory-light.svg#only-light){ loading=lazy }
![Memory of the surviving replica: with the WebSocket it goes from about 180 MB to 195 MB; with the Hidden Participant from about 305 MB to 425 MB as it joins the meetings of the dead replica](/assets/images/blog/2026/12/scalable-chat-livekit-websocket/failover-memory-dark.svg#only-dark){ loading=lazy }

| Median of 3 runs | Hidden Participant | WebSocket |
|---|---|---|
| First message saved after the failure | 20.4 s | 0.8 s |
| Backlog saved | 31.3 s | 1.3 s |
| Longest wait of a message | 25.0 s | 1.3 s |
| Surviving replica CPU, before and after | 0.16 and 0.23 cores | 0.07 and 0.08 cores |
| Extra CPU in the first minute | 4.0 CPU-seconds | 1.4 CPU-seconds |
| Surviving replica memory, before and after | 294 and 421 MB | 177 and 194 MB |
| LiveKit CPU before the failure | 0.25 cores | 0.13 cores |
| Messages lost or duplicated | 0 | 0 |

## Conclusion

We chose the WebSocket. Under the same conditions and on the same laptop, it consistently outperformed the Hidden Participant:

- **Capacity.** One replica saves about 1,000 meetings, compared with 300 for the Hidden Participant, using roughly half the CPU at every message rate.
- **The REST API.** Chat traffic does not affect its response times. With the Hidden Participant, the API slowed down once the replica became saturated. The REST-per-message approach made it unusable.
- **A dead replica.** Chat persistence resumes in about one second, rather than around 30.
- **The extremes.** Idle meetings and flooding clients add very little overhead.

For related configuration and deployment details, see:

- [OpenVidu Meet](/meet/index.md), the self-hosted videoconferencing application this chat belongs to.
- [OpenVidu High Availability](/docs/self-hosting/deployment-types.md), for running multiple Meet replicas.
