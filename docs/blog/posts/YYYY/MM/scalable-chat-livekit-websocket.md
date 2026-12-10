---
title: "Scaling chat in OpenVidu Meet: three transport strategies with LiveKit"
draft: false
date:
  created: 2026-12-03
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

![The three strategies for saving the chat of an OpenVidu Meet meeting: a REST call per message, a Hidden Participant that Meet joins to each meeting, and a copy over a WebSocket](/assets/images/blog/YYYY/MM/scalable-chat-livekit-websocket/poster-light.png#only-light "Three strategies for saving the chat"){ .round-corners }
![The three strategies for saving the chat of an OpenVidu Meet meeting: a REST call per message, a Hidden Participant that Meet joins to each meeting, and a copy over a WebSocket](/assets/images/blog/YYYY/MM/scalable-chat-livekit-websocket/poster-dark.png#only-dark "Three strategies for saving the chat"){ .round-corners }

Implementing a chat looks simple until it has to scale and survive failures in a high-availability deployment. People who join late must see the history, a reload must not lose a message, and any of several Meet replicas can die mid-meeting. In this post we explain the three strategies we considered to save the chat of every meeting in <a href="/meet/">OpenVidu Meet</a> 3.11, why we measured two of them, what the numbers said, and the one we implemented.

<!-- more -->

## How OpenVidu Meet builds on LiveKit

OpenVidu Meet is a complete videoconferencing application built on [LiveKit :fontawesome-solid-external-link:{.external-link-icon}](https://livekit.io){:target="_blank"}, the open source WebRTC framework. LiveKit carries everything live: audio, video and the chat, which travels between browsers through its data channels.



![OpenVidu Meet on LiveKit: browsers exchange audio, video and chat with LiveKit over WebRTC and talk to the Meet backend through its REST API and a WebSocket; the backend manages LiveKit's rooms and tokens, receives its webhooks, and stores its data in MongoDB, Redis and storage](/assets/images/blog/YYYY/MM/scalable-chat-livekit-websocket/meet-on-livekit-light.png#only-light){ .round-corners loading=lazy }
![OpenVidu Meet on LiveKit: browsers exchange audio, video and chat with LiveKit over WebRTC and talk to the Meet backend through its REST API and a WebSocket; the backend manages LiveKit's rooms and tokens, receives its webhooks, and stores its data in MongoDB, Redis and storage](/assets/images/blog/YYYY/MM/scalable-chat-livekit-websocket/meet-on-livekit-dark.png#only-dark){ .round-corners loading=lazy }

The OpenVidu Meet, a finished meeting app, handles everything around it: it creates the rooms, manage roles and permissions, handle recordings and manage the chat. The Nodejs backend provides a REST API and WebHooks for integrators who want to embed it in their own applications.

Until now, the chat messages were only stored in the browser's memory and not persisted. Saving the chat means getting every message from that live path into the backend's database (MongoDB).

## What we set out to achieve

- **History for latecomers.** Whoever joins a meeting sees the conversation so far.
- **No lost messages.** Not on a page reload, not when a server dies.
- **Horizontal scale.** It works with any number of Meet replicas.
- **Instant live chat.** Saving never slows down delivery between participants.
- **Same security.** Chat permissions and end-to-end encryption still hold.

## Three strategies we considered

All three rely on LiveKit for live delivery. What sets them apart is how each server receives its copy of a message, persists it, and acknowledges it back to the sender.

<a class="glightbox" href="/assets/videos/blog/YYYY/MM/scalable-chat-livekit-websocket/chat-strategies.mp4" data-type="video"><video class="round-corners lazy-video" src="/assets/videos/blog/YYYY/MM/scalable-chat-livekit-websocket/chat-strategies.mp4" preload="none" muted playsinline loop></video></a>

Before measuring anything, this is what we expected from each one on paper:

| | REST call per message | Hidden Participant | WebSocket |
|---|---|---|---|
| What we expected to be good | the simplest to build; any replica answers any request | the backend receives the chat over the same data channel the participants use; LiveKit enforces the permissions; the server stores exactly what was delivered | one small message on a socket that is already open; any replica stores any message; nothing to hold per meeting |
| What we expected to be bad | a request to the REST API every time someone types, competing with integrators and the web app; a full HTTP request delays every confirmation | one WebRTC connection per meeting held by the backend; one replica owns each meeting; recovery waits for LiveKit to notice a departure | one more connection per participant who writes; Meet has to enforce the permissions itself; the server trusts the copy the browser sends |

!!! info "How we measured"
    - **One laptop for everything**: an AMD Ryzen 7 5700U (8 cores, 16 threads) running the OpenVidu local deployment (LiveKit 1.13.7), MongoDB, Redis and Meet 3.11 on Node.js 24.
    - **Simulated participants**: Node.js processes with `@livekit/rtc-node` sending chat exactly as the Meet web app does, without audio or video.
    - **What we read**: the backend's CPU, memory and event loop delay, and how long each message took to be confirmed as saved.
    - **Read the shape, not the absolute values**: everything shared the same 8 cores.

## Strategy 1: REST call per message

**We discarded the REST call before building it, for two reasons.** Every message anyone types would become a request to Meet's REST API, the same API integrators and the web app depend on: a busy meeting would saturate it, and we did not want the chat competing with everything else for it. And every message would wait for a full HTTP request (through the load balancer, with its token checked again each time) before it is confirmed, adding delay to each one. To check it, we later measured a minimal prototype, with 40 meetings of 5 people saving their chat through it while we called four endpoints of the same API:

![Time within which 99% of the calls to four Meet REST API endpoints are answered while the same API saves the chat: about 10 to 30 ms with no chat, 70 to 120 ms at 200 messages per second and 13 to 16 seconds at 500](/assets/images/blog/YYYY/MM/scalable-chat-livekit-websocket/rest-api-p99-light.svg#only-light){ loading=lazy }
![Time within which 99% of the calls to four Meet REST API endpoints are answered while the same API saves the chat: about 10 to 30 ms with no chat, 70 to 120 ms at 200 messages per second and 13 to 16 seconds at 500](/assets/images/blog/YYYY/MM/scalable-chat-livekit-websocket/rest-api-p99-dark.svg#only-dark){ loading=lazy }

Up to 50 messages per second the API barely notices. At 200, most endpoints are already about 10 times slower. At 500, a call that took 8 ms takes 14 seconds, and the chat waits even longer:

![Time within which 99% of chat messages sent through the REST API are confirmed as saved: 28 ms at 50 messages per second, 195 ms at 200 and 30 seconds at 500](/assets/images/blog/YYYY/MM/scalable-chat-livekit-websocket/rest-confirm-light.svg#only-light){ loading=lazy }
![Time within which 99% of chat messages sent through the REST API are confirmed as saved: 28 ms at 50 messages per second, 195 ms at 200 and 30 seconds at 500](/assets/images/blog/YYYY/MM/scalable-chat-livekit-websocket/rest-confirm-dark.svg#only-dark){ loading=lazy }

The cost is not the write but the check: a request carries no state, so each one verifies the token and asks LiveKit for the room and the participant again, two LiveKit API calls per message, before storing it. Both messages and integrators queue behind them.

## Strategy 2: Hidden Participant

This strategy makes the backend one more participant of the meeting. The chat already travels through LiveKit's data channels, which receive each message once and forward it to every destination the sender names. We measured it because it lets the backend receive each message over the same transport the participants use and persist it, with no extra connection from the browser and with LiveKit's permissions applied to the copy too.

<a class="glightbox" href="/assets/videos/blog/YYYY/MM/scalable-chat-livekit-websocket/chat-strategy-hidden-participant.mp4" data-type="video"><video class="round-corners lazy-video" src="/assets/videos/blog/YYYY/MM/scalable-chat-livekit-websocket/chat-strategy-hidden-participant.mp4" preload="none" muted playsinline loop></video></a>

In a meeting that saves its chat, one Meet replica joins the LiveKit room as an extra participant, using LiveKit's Node SDK ([`@livekit/rtc-node` :fontawesome-solid-external-link:{.external-link-icon}](https://github.com/livekit/node-sdks){:target="_blank"}). Nobody in the meeting sees it, and it only listens. Each browser includes it among the recipients of its chat messages, so LiveKit hands it a copy of each one. Meet stores that copy in MongoDB and confirms it to the sender.

!!! info "Nobody chooses that replica"
    The Hidden Participant is joined by whichever replica receives LiveKit's webhook for the
    meeting, not  how busy each replica is.

### How many meetings one replica can save

Each saved meeting costs the backend one WebRTC connection, whatever its chat traffic. In our tests, with 10 to 200 meetings of two people, each sending one message every 5 seconds, we identified a performance bottleneck in `@livekit/rtc-node` 1.2.3, which became noticeable between 50 and 100 meetings.

Digging deeper, we traced much of the overhead to internal logs being forwarded to JavaScript for every room, even when they weren't needed. Disabling this forwarding significantly reduced CPU usage in our tests.

We contributed the improvements upstream to help the LiveKit community:

- [livekit/node-sdks#793 :fontawesome-solid-external-link:{.external-link-icon}](https://github.com/livekit/node-sdks/pull/793){:target="_blank"} — avoids unnecessary log forwarding.
- [livekit/node-sdks#792 :fontawesome-solid-external-link:{.external-link-icon}](https://github.com/livekit/node-sdks/pull/792){:target="_blank"} — improves performance when joining and leaving thousands of rooms.

Real-world usage helps uncover opportunities to improve open-source projects, and contributing those improvements benefits everyone.


![Backend CPU while saving the chat of 10, 50, 100 and 200 meetings: with rtc-node as published it reaches 1.3 cores at 100 meetings; with the log capture off it stays at 0.4 cores for 100 meetings and 0.95 for 200](/assets/images/blog/YYYY/MM/scalable-chat-livekit-websocket/e1-cpu-light.svg#only-light){ loading=lazy }
![Backend CPU while saving the chat of 10, 50, 100 and 200 meetings: with rtc-node as published it reaches 1.3 cores at 100 meetings; with the log capture off it stays at 0.4 cores for 100 meetings and 0.95 for 200](/assets/images/blog/YYYY/MM/scalable-chat-livekit-websocket/e1-cpu-dark.svg#only-dark){ loading=lazy }

At 100 meetings, 67 of the 100 Hidden Participants could not even finish joining. With one change to the SDK, the same backend saved the chat of 200 meetings (80 messages per second) with 0.95 cores and 940 MB, 99.8% of the messages confirmed within the run, and 99% of them within 92 ms.




### Where it hit its limits

With the SDK fixed and the design hardened, four things kept counting against it:

- **Its event loop saturates.** Every message and every confirmation goes through the replica's single Node.js event loop: at 200 messages per second, saving to MongoDB took 27% of its processor time and confirming through LiveKit another 9%. LiveKit pays too: its CPU went from 0.35 to 1.16 cores while the Hidden Participant saved 200 messages per second.
- **One noisy client hurts everyone on its replica.** A modified client sending 1,000 messages per second saturated the replica (event loop at 99%, 1.3 GB of memory), and 27% of the other meetings' messages were still unconfirmed a minute after the flood. A per-sender limit fixed the losses, but the replica still spends about 1.4 cores reading what it refuses.
- **A media server restart could stop saving for good.** Every LiveKit restart left 1 to 4 of 20 meetings never saved again, because the Hidden Participant could come back before the people and LiveKit then rebuilt the room without Meet's settings. Fixing it took more logic around the meeting's lifecycle.
- **A crash takes about 30 seconds to recover from.** A killed replica's Hidden Participants vanish without saying goodbye; LiveKit notices about 21 seconds later, and only then can another replica take over.

Each saved meeting is also a WebRTC connection from the Meet server to the media server, which the network between them has to allow.

## Strategy 3: WebSocket

Live delivery stays exactly as it was. The browser sends the server its copy over a connection of its own. Each browser sends a copy of every message it writes, `{ messageId, text }`, over Meet's realtime WebSocket to one replica. That replica stores it and answers with the message id on the same socket. Nothing else happens per message:

<a class="glightbox" href="/assets/videos/blog/YYYY/MM/scalable-chat-livekit-websocket/chat-strategy-websocket.mp4" data-type="video"><video class="round-corners lazy-video" src="/assets/videos/blog/YYYY/MM/scalable-chat-livekit-websocket/chat-strategy-websocket.mp4" preload="none" muted playsinline loop></video></a>


- **Checked on connection.** The replica validates the participant's token, permissions, LiveKit presence and meeting settings once when the socket opens. Messages only require a database write.
- **Revoked when needed.** Kicks, permission changes, departures and meeting endings close affected sockets.
- **Opened on demand.** Read-only participants use no server resources. Unresponsive sockets are reopened after 5 seconds.
- **Rate-limited per sender.** Each replica allows 5 messages per second, with bursts of up to 20. Excess messages aren't acknowledged, so the browser retries them later.

There is no Redis on the path of a message and no room affinity: any replica stores any message, and MongoDB is the only state they share for it. Encrypted rooms send no copy.

When a replica dies there is nothing to take over: its sockets close, the browsers reconnect through the load balancer to another replica in about a second, and resend what was not confirmed.

<a class="glightbox" href="/assets/videos/blog/YYYY/MM/scalable-chat-livekit-websocket/chat-failover.mp4" data-type="video"><video class="round-corners lazy-video" src="/assets/videos/blog/YYYY/MM/scalable-chat-livekit-websocket/chat-failover.mp4" preload="none" muted playsinline loop></video></a>


**TODO: REVISAR**

What it gives up is one guarantee the Hidden Participant had for free: the server stores the copy the browser sends, not the message LiveKit delivered. A modified client holding `chatWrite` could store a text different from the one it sent live. We accepted that, because it can only ever store it under its own identity.

## Comparing both

On paper each wins somewhere: the Hidden Participant reuses LiveKit's routing and permissions, the WebSocket keeps the backend's work to one write per message. What decides between them is how they behave under load, with many meetings and when a replica dies, so we built both, hardened and optimized them the same way, and measured them side by side.

| | REST call per message | Hidden Participant | WebSocket |
|---|---|---|---|
| How the server gets the copy | an HTTP request per message | LiveKit delivers it to a participant Meet joins to the meeting | over one WebSocket per browser |
| For | simplest to build | the copy is exactly what LiveKit delivered; permissions stay in LiveKit | one small message on an open socket; any replica takes it |
| Against | a request to Meet's REST API every time someone types | one WebRTC connection per meeting inside a Node.js process | the server trusts the copy the browser sends |

Both rely on the same three pieces to lose nothing, with no message queue:

1. **An id per message.** The browser gives each message a UUID. MongoDB has a unique index on room, sender and message id and the server stores with an upsert, so a message stored twice is stored once and the integrator's `chatMessageReceived` webhook is sent at most once.
2. **A confirmation.** Once the message is in MongoDB, the server confirms its id to the sender. A failed write confirms nothing.
3. **A resend buffer in the browser.** Each browser keeps its unconfirmed messages in order, one on its way at a time, and sends it again every 5 seconds until it is confirmed.

Under load, a replica writes together the messages that arrive while its previous write is in flight, without waiting to form a group.

### How many meetings one replica saves

One replica saves the chat of 300 meetings of two with the Hidden Participant and about 1,000 with the WebSocket before 1 in 100 messages takes more than a second to be saved.

![Meetings of two one replica can save before 1 in 100 messages takes over a second to be saved: 300 with the Hidden Participant, 1,000 with the WebSocket](/assets/images/blog/YYYY/MM/scalable-chat-livekit-websocket/capacity-light.svg#only-light){ loading=lazy }
![Meetings of two one replica can save before 1 in 100 messages takes over a second to be saved: 300 with the Hidden Participant, 1,000 with the WebSocket](/assets/images/blog/YYYY/MM/scalable-chat-livekit-websocket/capacity-dark.svg#only-dark){ loading=lazy }

The Hidden Participant gave the same answer in all three runs: at 400 meetings its event loop saturated and only 28% of the messages were saved within the run. The WebSocket's figure is a floor: in two runs the replica still saved 99% within a second at 1,000 meetings, and it was the laptop's load generator that ran out at 1,500; in the third, the replica crossed the second at 1,000 and the answer was 800.

The curves show why: the Hidden Participant pays CPU and memory for every meeting it joins, the WebSocket only for the messages it writes. At 300 meetings the Hidden Participant used 1 core and 900 MB; at 1,000 the WebSocket used 0.45 cores and 370 MB.

![CPU, memory and the time within which 99% of messages are saved of one replica saving the chat of 10 to 1,000 meetings of two: the Hidden Participant reaches 1.4 cores, 1.1 GB and over a minute at 400 meetings; the WebSocket 0.45 cores, 370 MB and 0.8 seconds at 1,000](/assets/images/blog/YYYY/MM/scalable-chat-livekit-websocket/saturation-light.svg#only-light){ loading=lazy }
![CPU, memory and the time within which 99% of messages are saved of one replica saving the chat of 10 to 1,000 meetings of two: the Hidden Participant reaches 1.4 cores, 1.1 GB and over a minute at 400 meetings; the WebSocket 0.45 cores, 370 MB and 0.8 seconds at 1,000](/assets/images/blog/YYYY/MM/scalable-chat-livekit-websocket/saturation-dark.svg#only-dark){ loading=lazy }

### Throughput: half the CPU at every rate

![Meet replica CPU while saving the chat of 40 meetings of 5: the WebSocket uses 0.21, 0.55 and 0.83 cores at 50, 200 and 500 messages per second; the Hidden Participant 0.42, 1.15 and 1.73, with its event loop 99% busy at 500](/assets/images/blog/YYYY/MM/scalable-chat-livekit-websocket/cpu-transports-light.svg#only-light){ loading=lazy }
![Meet replica CPU while saving the chat of 40 meetings of 5: the WebSocket uses 0.21, 0.55 and 0.83 cores at 50, 200 and 500 messages per second; the Hidden Participant 0.42, 1.15 and 1.73, with its event loop 99% busy at 500](/assets/images/blog/YYYY/MM/scalable-chat-livekit-websocket/cpu-transports-dark.svg#only-dark){ loading=lazy }

![Time within which 99% of messages are confirmed as saved: the WebSocket takes 10, 16 and 30 ms at 50, 200 and 500 messages per second; the Hidden Participant 18 ms, 46 ms and 1.2 seconds](/assets/images/blog/YYYY/MM/scalable-chat-livekit-websocket/confirm-p99-light.svg#only-light){ loading=lazy }
![Time within which 99% of messages are confirmed as saved: the WebSocket takes 10, 16 and 30 ms at 50, 200 and 500 messages per second; the Hidden Participant 18 ms, 46 ms and 1.2 seconds](/assets/images/blog/YYYY/MM/scalable-chat-livekit-websocket/confirm-p99-dark.svg#only-dark){ loading=lazy }

| Messages/s | Hidden Participant CPU | Half / 99% saved within | WebSocket CPU | Half / 99% saved within |
|---|---|---|---|---|
| 50 | 0.42 cores | 7 ms / 18 ms | 0.21 cores | 4 ms / 10 ms |
| 200 | 1.15 cores | 14 ms / 46 ms | 0.55 cores | 5 ms / 16 ms |
| 500 | 1.73 cores, loop 99% busy | 0.2 s / 1.2 s | 0.83 cores | 12 ms / 30 ms |

Both confirmed every message. At 500 messages per second the Hidden Participant's replica was saturated and varied from run to run, with a median confirmation between 0.2 and 2.9 seconds. The optimizations mattered for both: grouped writes, among other changes, took the WebSocket at 500 messages per second from a median of 7.6 seconds to 12 ms, and the Hidden Participant from a third of the messages unconfirmed at the end of the run to none.

### Impact on the REST API

The chat is saved by the same Node.js process that answers Meet's REST API. With the Hidden Participant, the event loop that saturates at 500 messages per second is also the one integrators' calls wait on. We called the same four endpoints as with the REST prototype while each strategy saved the chat of 40 meetings of 5:

![Time within which 99% of GET /rooms/{roomId} calls are answered while the same replica saves 0 to 500 chat messages per second: with the Hidden Participant it goes from 8 ms to 30 ms at 200 and 0.77 seconds at 500; with the WebSocket it stays between 8 and 12 ms](/assets/images/blog/YYYY/MM/scalable-chat-livekit-websocket/api-impact-light.svg#only-light){ loading=lazy }
![Time within which 99% of GET /rooms/{roomId} calls are answered while the same replica saves 0 to 500 chat messages per second: with the Hidden Participant it goes from 8 ms to 30 ms at 200 and 0.77 seconds at 500; with the WebSocket it stays between 8 and 12 ms](/assets/images/blog/YYYY/MM/scalable-chat-livekit-websocket/api-impact-dark.svg#only-dark){ loading=lazy }

The other three endpoints behaved the same: with the WebSocket none went above 18 ms at any rate, with the Hidden Participant they reached 0.3 to 0.86 seconds at 500 messages per second. The REST prototype, for reference, took 13 to 16 seconds.

### What the whole system pays

The Hidden Participant does not only cost Meet. With two replicas saving 40 messages per second, it doubles the CPU of LiveKit too, while MongoDB costs the same with both because it writes the same messages.

![CPU of the whole system with two Meet replicas saving 40 messages per second: with the Hidden Participant the Meet replicas use 0.32 cores, LiveKit 0.25, MongoDB 0.09 and Redis 0.02; with the WebSocket the replicas use 0.13, LiveKit 0.12, MongoDB 0.09 and Redis 0.01](/assets/images/blog/YYYY/MM/scalable-chat-livekit-websocket/system-cpu-light.svg#only-light){ loading=lazy }
![CPU of the whole system with two Meet replicas saving 40 messages per second: with the Hidden Participant the Meet replicas use 0.32 cores, LiveKit 0.25, MongoDB 0.09 and Redis 0.02; with the WebSocket the replicas use 0.13, LiveKit 0.12, MongoDB 0.09 and Redis 0.01](/assets/images/blog/YYYY/MM/scalable-chat-livekit-websocket/system-cpu-dark.svg#only-dark){ loading=lazy }

### Idle meetings and floods

![Meet replica CPU with 200 idle meetings of two (Hidden Participant 0.12 cores, WebSocket 0.01) and while refusing one client that sends 1,000 messages per second (Hidden Participant 1.41 cores, WebSocket 0.07)](/assets/images/blog/YYYY/MM/scalable-chat-livekit-websocket/extremes-light.svg#only-light){ loading=lazy }
![Meet replica CPU with 200 idle meetings of two (Hidden Participant 0.12 cores, WebSocket 0.01) and while refusing one client that sends 1,000 messages per second (Hidden Participant 1.41 cores, WebSocket 0.07)](/assets/images/blog/YYYY/MM/scalable-chat-livekit-websocket/extremes-dark.svg#only-dark){ loading=lazy }

- **Idle meetings cost the WebSocket nothing.** With the socket opened at the first message, 200 meetings of two idle people cost its replica 0.01 cores and 200 MB. The Hidden Participant pays for its LiveKit connections from the moment each meeting starts: 0.12 cores and 520 MB for the same 200 meetings, with nobody writing.
- **A flood stays with the flooder.** Before the per-sender limit, a client sending 1,000 messages per second got 11,717 messages stored through the WebSocket, each with its webhook to the integrator; the Hidden Participant stored 8,916 and left 27% of other meetings' messages unconfirmed. With the limit both store about 300 of the flood and confirm every other message, but refusing the rest costs the WebSocket 0.07 cores and the Hidden Participant 1.41, because it still receives and reads every message LiveKit hands it.

### When a replica dies

The chaos runs lost and duplicated nothing with either design when a replica was killed, stopped or frozen, the network was cut or reset, or Redis or MongoDB were paused or restarted. A LiveKit restart passed every run with the WebSocket, which joins nothing to the meeting; with the Hidden Participant, after the fix above, saving resumed about 23 seconds after LiveKit was back. Where they differ most is a dead replica, which the last run followed second by second: 40 people in 20 meetings, one message per second each, and one of the two replicas killed 30 seconds in, serving 20 of the 40 senders in the runs charted here.

![Unconfirmed messages of the senders served by the killed replica, on a log scale: with the WebSocket at most 17 messages wait and all are saved 1.3 seconds after the failure; with the Hidden Participant the backlog grows to about 400 messages in 20 seconds and is saved in steps until 31 seconds after the failure](/assets/images/blog/YYYY/MM/scalable-chat-livekit-websocket/failover-backlog-light.svg#only-light){ loading=lazy }
![Unconfirmed messages of the senders served by the killed replica, on a log scale: with the WebSocket at most 17 messages wait and all are saved 1.3 seconds after the failure; with the Hidden Participant the backlog grows to about 400 messages in 20 seconds and is saved in steps until 31 seconds after the failure](/assets/images/blog/YYYY/MM/scalable-chat-livekit-websocket/failover-backlog-dark.svg#only-dark){ loading=lazy }

- **WebSocket:** the 20 sockets reopened on the other replica 0.8 to 1.3 seconds later; at most 17 messages waited, none longer than 1.4 seconds.
- **Hidden Participant:** nothing from the dead replica's meetings is saved for 20 seconds, until LiveKit reports its participants gone and the other replica joins. By then about 400 messages wait in the browsers. The per-sender limit takes a burst from each and the rest comes on the next 5-second resend, so the backlog empties in steps and is gone after 31 seconds. The longest wait was 25 seconds.

![CPU of the surviving replica, 2-second mean: with the WebSocket it stays near 0.1 cores, with a brief rise to 0.2 as the sockets reconnect; with the Hidden Participant it peaks at 0.4 to 0.6 cores three times, 5 seconds apart, while it saves the backlog and settles at 0.23 cores](/assets/images/blog/YYYY/MM/scalable-chat-livekit-websocket/failover-cpu-light.svg#only-light){ loading=lazy }
![CPU of the surviving replica, 2-second mean: with the WebSocket it stays near 0.1 cores, with a brief rise to 0.2 as the sockets reconnect; with the Hidden Participant it peaks at 0.4 to 0.6 cores three times, 5 seconds apart, while it saves the backlog and settles at 0.23 cores](/assets/images/blog/YYYY/MM/scalable-chat-livekit-websocket/failover-cpu-dark.svg#only-dark){ loading=lazy }

![Memory of the surviving replica: with the WebSocket it goes from about 180 MB to 195 MB; with the Hidden Participant from about 305 MB to 425 MB as it joins the meetings of the dead replica](/assets/images/blog/YYYY/MM/scalable-chat-livekit-websocket/failover-memory-light.svg#only-light){ loading=lazy }
![Memory of the surviving replica: with the WebSocket it goes from about 180 MB to 195 MB; with the Hidden Participant from about 305 MB to 425 MB as it joins the meetings of the dead replica](/assets/images/blog/YYYY/MM/scalable-chat-livekit-websocket/failover-memory-dark.svg#only-dark){ loading=lazy }

The surviving replica pays differently too. With the WebSocket it carried twice the senders for barely more CPU. With the Hidden Participant it took the backlog in three bursts, and each meeting it took over added a WebRTC connection to its process, about 130 MB in all; the 20 reopened sockets added 17 MB.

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

| | Hidden Participant | WebSocket |
|---|---|---|
| CPU at 200 messages/s | 1.15 cores | 0.55 cores |
| 99% saved within, at 500 messages/s | 1.2 s, replica saturated | 30 ms |
| Meetings of two one replica saves | 300 | about 1,000 |
| Cost of a saved meeting | one WebRTC connection, always | nothing until someone writes |
| A sender over the limit | about 1.4 cores on its replica | 0.07 cores on its replica |
| Saving resumes after a replica dies | about 30 s | about 1 s |
| Meet must reach the media server over WebRTC | yes | no |

The Hidden Participant was a design worth building: it kept permissions in LiveKit and taught us something about LiveKit's Node SDK that we could send upstream. But its cost grows with the meetings a replica holds, all inside one event loop, and its recovery depends on LiveKit noticing a departure. The WebSocket turns the copy into one small message on an open socket: any replica takes it, the work per message is one write, and a dead replica is replaced by the next reconnection.

- **Scalability.** No replica owns a meeting, so capacity grows by adding replicas behind the load balancer, and the cost follows the messages written, not the meetings open. In exchange, every participant who writes holds one more connection to Meet, the load balancer has to carry WebSockets, and the per-sender limit is counted on each replica: a modified client that opens a socket on every replica is held to it once per replica. Many participants behind one address reconnecting at once may also hit the API rate limit of that address and retry with backoff.
- **Versatility.** Saving needs no WebRTC connection from the Meet server to the media server, so nothing has to be opened in the network between them, and it does not depend on how LiveKit treats a hidden participant. In exchange, saving is Meet's own protocol: Meet checks the permissions LiveKit used to enforce, and stores the copy the browser sends.

The saved chat ships with OpenVidu Meet 3.11. A room saves its chat by default when it is created through the REST API, and the room wizard has a "Save the room's chat" toggle and a choice of what people who join see: nothing earlier, the meeting in progress or also earlier meetings.

- [Chat settings of a room](/meet/features/meetings/configuration.md), including how integrators can send system messages and receive every message through a webhook or an embedded event.
- [OpenVidu High Availability](/docs/self-hosting/deployment-types.md), for running several Meet replicas.
