---
title: "Saving a LiveKit chat at scale: why we chose a WebSocket"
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

# Saving a LiveKit chat at scale: why we chose a WebSocket

![Meet replica CPU while saving the chat of 40 meetings of 5: the WebSocket uses about half the CPU of the hidden participant at 50, 200 and 500 messages per second](/assets/images/blog/YYYY/MM/scalable-chat-livekit-websocket/poster-light.png#only-light "Saving the chat of every meeting"){ .round-corners }
![Meet replica CPU while saving the chat of 40 meetings of 5: the WebSocket uses about half the CPU of the hidden participant at 50, 200 and 500 messages per second](/assets/images/blog/YYYY/MM/scalable-chat-livekit-websocket/poster-dark.png#only-dark "Saving the chat of every meeting"){ .round-corners }

A meeting chat looks like the easiest feature of a video call app. Text goes in, text comes out. Then someone reloads the page and their messages are gone, a colleague joins ten minutes late and sees an empty panel, and the server that should have kept a copy restarts in the middle of the meeting. For <a href="/meet/">OpenVidu Meet</a> 3.11 we wanted the chat saved on the server, readable by whoever joins later, without making the live chat any slower.

<!-- more -->

!!! abstract "What's in this post"
    The three designs we measured for saving every chat message of a LiveKit meeting across any
    number of Meet replicas: a REST call per message, a hidden participant that the backend joins
    to each meeting, and a copy of each message sent over a WebSocket. Why the WebSocket won, how
    it stays lossless when a replica dies, the numbers behind the choice, and the improvement to
    LiveKit's Node SDK we found on the way and sent upstream.

The short version: live delivery stays on LiveKit, untouched, and each browser also sends a copy of its message over Meet's WebSocket to any replica, only to be stored and confirmed. At 500 messages per second one replica did that with 0.83 cores and confirmed every message within 30 ms (p99). The hidden participant needed 1.73 cores with its event loop 99% busy, and took 1.2 seconds.

The three strategies side by side: where each message goes to be delivered, saved and confirmed.

<a class="glightbox" href="/assets/videos/blog/YYYY/MM/scalable-chat-livekit-websocket/chat-strategies.mp4" data-type="video"><video class="round-corners lazy-video" src="/assets/videos/blog/YYYY/MM/scalable-chat-livekit-websocket/chat-strategies.mp4" preload="none" muted playsinline loop></video></a>

## What saving the chat has to guarantee

These were the requirements, and each one ruled something out:

- **People who join later see the history.** That means the server keeps every message, not the browsers.
- **Nothing is lost when someone reloads or a server dies.** A message is either saved or still pending in the sender's browser, never silently dropped.
- **Any number of Meet replicas.** OpenVidu High Availability runs several Meet backends behind a load balancer, sharing MongoDB and Redis. Whatever we build cannot assume one process.
- **Live delivery stays as fast as it was.** The chat already travelled between browsers through LiveKit's data channels, in a few milliseconds. Saving it must not add a hop to that path.
- **Permissions and encryption still hold.** Who can read and write the chat is enforced by LiveKit grants (`canPublishData`) and by sending each message only to the participants allowed to read it, and saving must honor the same rights. Rooms with end-to-end encryption are never saved, because the server cannot read their messages.

## Strategy 1: a REST call per message

The first prototype was the obvious one. Live delivery stayed on LiveKit, and the browser also posted each message to the backend in an HTTP request; the backend stored it and confirmed it to the sender through LiveKit's data channel. It was also the slowest. With 100 messages per second it confirmed them in 91 ms at the median and 159 ms at p99, and at 200 messages per second it collapsed.

<a class="glightbox" href="/assets/videos/blog/YYYY/MM/scalable-chat-livekit-websocket/chat-strategy-rest.mp4" data-type="video"><video class="round-corners lazy-video" src="/assets/videos/blog/YYYY/MM/scalable-chat-livekit-websocket/chat-strategy-rest.mp4" preload="none" muted playsinline loop></video></a>

A request per message pays for a whole HTTP exchange every time someone types. We needed the backend to receive messages more cheaply, and two ways were left: let LiveKit hand it a copy, or keep a connection open from each browser.

## Strategy 2: the backend joins the meeting as a hidden participant

LiveKit already does the hard part. It receives each chat message once and forwards it to every destination the sender names. So instead of putting the backend in front of the browsers, we made it one more destination.

<a class="glightbox" href="/assets/videos/blog/YYYY/MM/scalable-chat-livekit-websocket/chat-strategy-hidden-participant.mp4" data-type="video"><video class="round-corners lazy-video" src="/assets/videos/blog/YYYY/MM/scalable-chat-livekit-websocket/chat-strategy-hidden-participant.mp4" preload="none" muted playsinline loop></video></a>

![The hidden participant: browsers send each message through LiveKit to the other participants and to a hidden participant held by a Meet replica, which stores it in MongoDB and confirms it to the sender](/assets/images/blog/YYYY/MM/scalable-chat-livekit-websocket/chat-hidden-participant-light.svg#only-light){ loading=lazy }
![The hidden participant: browsers send each message through LiveKit to the other participants and to a hidden participant held by a Meet replica, which stores it in MongoDB and confirms it to the sender](/assets/images/blog/YYYY/MM/scalable-chat-livekit-websocket/chat-hidden-participant-dark.svg#only-dark){ loading=lazy }

In a meeting that saves its chat, one Meet replica joins the LiveKit room through the [LiveKit Node SDK :fontawesome-solid-external-link:{.external-link-icon}](https://github.com/livekit/node-sdks){:target="_blank"} (`@livekit/rtc-node`) with a reserved identity, `meet.chatStore`. Its token makes it invisible and passive:

```typescript
token.kind = 'agent';
token.addGrant({
	roomJoin: true,
	room: roomId,
	hidden: true,          // not listed to the other participants
	agent: true,
	canSubscribe: true,
	canPublish: false,     // it never sends media...
	canPublishData: false  // ...nor data: it only listens
});
```

Each browser adds `meet.chatStore` to the destinations of the chat messages it sends. LiveKit hands the hidden participant one copy of each message, it stores that copy in MongoDB and Meet confirms it to the sender with a `meet_chat_message_saved` signal. Being of the `agent` kind, LiveKit does not report the room as being recorded, as it would for a hidden participant of the default kind, and Meet leaves it out of its participant counts, lists and webhooks.

It's an elegant design: the backend receives a copy and never forwards one, and permissions stay in LiveKit. What it costs is one LiveKit connection per saved meeting, held inside a Node.js process. That is where we started measuring.

### How many meetings one replica can save

Each saved meeting costs the backend one WebRTC connection, whatever its chat traffic. We measured 10 to 200 meetings of two people, one message every 5 seconds per person.

![Backend CPU while saving the chat of 10, 50, 100 and 200 meetings: with rtc-node as published it reaches 1.3 cores and a saturated event loop at 100 meetings; with the log capture off it stays at 0.4 cores for 100 meetings and 0.95 for 200](/assets/images/blog/YYYY/MM/scalable-chat-livekit-websocket/e1-cpu-light.svg#only-light){ loading=lazy }
![Backend CPU while saving the chat of 10, 50, 100 and 200 meetings: with rtc-node as published it reaches 1.3 cores and a saturated event loop at 100 meetings; with the log capture off it stays at 0.4 cores for 100 meetings and 0.95 for 200](/assets/images/blog/YYYY/MM/scalable-chat-livekit-websocket/e1-cpu-dark.svg#only-dark){ loading=lazy }

With `@livekit/rtc-node` 1.2.3 as published, the backend fell over between 50 and 100 meetings:

| Meetings | CPU (cores) | Event loop p99 | Memory | Messages confirmed (p99) |
|---|---|---|---|---|
| 10 | 0.10 | 3 ms | 412 MB | 99.6% (14 ms) |
| 50 | 0.61 | 27 ms | 2,565 MB | 99.9% (16 s) |
| 100 | 1.30, loop 100% busy | 131 ms | 4,081 MB | none in 60 s |
| 200 | 1.39, loop 100% busy | 272 ms | 6,462 MB | none in 60 s |

At 100 meetings, 67 of the 100 hidden participants could not even finish joining. With one change to the SDK, explained next, the same backend saved the chat of 200 meetings (80 messages per second) with 0.95 cores and 940 MB, 99.8% of the messages confirmed within the run and a p99 of 92 ms.

### What we found in the LiveKit Node SDK, and sent upstream

The backend's CPU went up much faster than its work did, and the event loop delay with it. Looking into it took us below our own code: most of what the process handled were events from LiveKit's native layer that nothing consumed.

`@livekit/rtc-node` wraps LiveKit's Rust SDK through an FFI layer. When it starts that layer, it asks it to capture the native logs and hand them to JavaScript (`captureLogs`, on by default since the SDK's first commit). In capture mode the Rust logger accepts every record down to trace level, including libwebrtc's dump of each data channel packet. Each one crosses into JavaScript as an event, is decoded and is delivered to every room the process holds, and the SDK has no handler for them, so all of them are discarded. In the measurements we attached to the pull request, 10 rooms forwarded about 51,000 log records in 17 seconds, and a process holding 100 rooms handled about 7,000 events per second.

For most applications that cost goes unnoticed: an agent or a bot usually holds one room per process. A backend that holds one room per meeting is the case where it adds up, because every room receives the events of all the others.

The change is one argument: initialize the FFI layer without capturing logs. Native logs then go to the standard Rust logger, so `RUST_LOG` controls them again. We sent it to LiveKit as [livekit/node-sdks#793 :fontawesome-solid-external-link:{.external-link-icon}](https://github.com/livekit/node-sdks/pull/793){:target="_blank"}, together with [#792 :fontawesome-solid-external-link:{.external-link-icon}](https://github.com/livekit/node-sdks/pull/792){:target="_blank"}, which stops routing events to a room after the server disconnects it, something a long-lived process that joins and leaves thousands of rooms runs into. While we evaluated this design, Meet applied the first one as a `pnpm` patch.

### Where the hidden participant hit its limits

With the SDK fixed, we hardened the design and kept measuring it. Four things kept counting against it:

- **Its event loop saturates.** Every message reaches the Node.js process through the native binding, and every confirmation is an HTTP call to LiveKit's server API. In our first measurements at 200 messages per second, MongoDB took 27% of the replica's active processor time and those confirmations another 9%. Saving costs LiveKit too: its CPU went from 0.35 cores with nothing saved to 1.16 cores while the hidden participant saved 200 messages per second.
- **One noisy client hurts everyone on that replica.** A modified client sending 1,000 messages per second saturated the replica that saved its meeting (event loop at 99%, 1.3 GB of memory), and 27% of the other meetings' messages were still unconfirmed a minute after the flood ended. A per-sender limit fixed the losses, but a sender over the limit still costs the replica about 1.5 cores, because its messages still reach the hidden participant.
- **A media server restart could stop saving for good.** In our chaos runs, every LiveKit restart left 1 to 4 of 20 meetings never saved again. When the hidden participant reconnected before the people did, LiveKit reloaded the meeting's room with the configuration of that participant's token. Making it leave on a reconnection and join only where a person is connected fixed it, at the price of more logic around the meeting's lifecycle.
- **A crash takes about 30 seconds to recover from.** When a replica dies, its hidden participants vanish without saying goodbye. LiveKit sends their `participant_left` webhook about 21 seconds after a process killed with `SIGKILL`, and only then can another replica join a new one.

Each saved meeting is also a WebRTC connection from the Meet server to the media server, which the network has to allow: about 5 sockets per meeting once we made it gather its network routes only once, down from about 80.

## Strategy 3: a copy over a WebSocket, live delivery untouched

The design we chose doesn't put the backend between the browsers either. Live delivery stays exactly as it was: each message travels as a text stream through LiveKit's data channel, only to the participants allowed to read it. What changes is how the server gets its copy.

<a class="glightbox" href="/assets/videos/blog/YYYY/MM/scalable-chat-livekit-websocket/chat-strategy-websocket.mp4" data-type="video"><video class="round-corners lazy-video" src="/assets/videos/blog/YYYY/MM/scalable-chat-livekit-websocket/chat-strategy-websocket.mp4" preload="none" muted playsinline loop></video></a>

![The chosen design: browsers send each message through LiveKit to the other participants and, in parallel, a copy over a WebSocket to any Meet replica, which stores it in MongoDB and confirms it on the same socket; Redis carries only revocations](/assets/images/blog/YYYY/MM/scalable-chat-livekit-websocket/chat-websocket-hybrid-light.svg#only-light){ loading=lazy }
![The chosen design: browsers send each message through LiveKit to the other participants and, in parallel, a copy over a WebSocket to any Meet replica, which stores it in MongoDB and confirms it on the same socket; Redis carries only revocations](/assets/images/blog/YYYY/MM/scalable-chat-livekit-websocket/chat-websocket-hybrid-dark.svg#only-dark){ loading=lazy }

Each browser also sends a copy of every message it writes, `{ messageId, text }`, over Meet's realtime WebSocket to whichever replica the load balancer picks. That replica stores it and answers with the message id on the same socket. Nothing else happens per message:

- **Checked once, when the socket opens.** The browser opens it with the room member token it joined the meeting with. The replica verifies the token, checks that it holds the `chatRead` and `chatWrite` permissions, that LiveKit lists the participant in the meeting and that the meeting saves its chat. From then on, the only I/O per message is the database write.
- **Revoked off the path of a message.** A kick, a permission change, a departure or the end of the meeting is published on the Redis channel Meet's realtime connections already use. The replica that holds the socket checks it again and closes it if it no longer passes. Every socket is also checked again every 5 minutes as a safety net.
- **Opened at the first message.** A participant who only reads costs the server nothing. A socket that does not answer within 5 seconds is taken for broken, and the browser reopens it.
- **A limit per sender.** Each replica stores 5 messages per second per participant, with a burst of 20, counted in memory. No legitimate client reaches it. What exceeds it is neither stored nor confirmed, so the browser sends it again a few seconds later.

There is no Redis on the path of a message and no room affinity: any replica stores any message, and MongoDB is the only state the replicas share for it. Encrypted rooms never save their chat, so their browsers send no copy.

What it gives up is one guarantee the hidden participant had for free: the server stores the copy the browser sends, not the message LiveKit delivered. A modified client holding `chatWrite` could store a text different from the one it sent live. We accepted that, because it can only ever store it under its own identity.

## Making it lossless without a queue

Both designs share the same three pieces to make sure nothing is lost, and neither needs a message queue.

![Sequence: the sender sends message m1 over the WebSocket, the write fails and nothing is confirmed, after 5 seconds the browser reopens the socket and sends m1 again with the same id, it is stored and confirmed, and a late duplicate is ignored by the unique index](/assets/images/blog/YYYY/MM/scalable-chat-livekit-websocket/chat-ack-resend-light.svg#only-light){ loading=lazy }
![Sequence: the sender sends message m1 over the WebSocket, the write fails and nothing is confirmed, after 5 seconds the browser reopens the socket and sends m1 again with the same id, it is stored and confirmed, and a late duplicate is ignored by the unique index](/assets/images/blog/YYYY/MM/scalable-chat-livekit-websocket/chat-ack-resend-dark.svg#only-dark){ loading=lazy }

1. **An id per message.** The browser gives each message a UUID. MongoDB has a unique index on room, sender and message id, and the server stores with an upsert, so the same message stored twice is stored once and the integrator's `chatMessageReceived` webhook is sent at most once.
2. **A confirmation.** Once the message is in MongoDB, the server confirms its id to the sender. A failed write confirms nothing.
3. **A resend buffer in the browser.** Each browser keeps its unconfirmed messages in order, with one on its way at a time, and sends it again every 5 seconds until it is confirmed.

Under load, a replica writes together the messages that arrive while its previous write is in flight. It adds no wait to form a group, so a lone message is still written at once.

That is enough for a replica failure too, and with the WebSocket there is nothing to take over. No replica owns a meeting: when one dies, its sockets close, and the browsers reconnect through the load balancer to another replica in about a second and send whatever was not confirmed.

![A replica fails: the browser's saving socket closes, it reopens it through the load balancer on another replica in about a second and resends its unconfirmed messages, which are stored and confirmed on the new socket](/assets/images/blog/YYYY/MM/scalable-chat-livekit-websocket/chat-failover-light.svg#only-light){ loading=lazy }
![A replica fails: the browser's saving socket closes, it reopens it through the load balancer on another replica in about a second and resends its unconfirmed messages, which are stored and confirmed on the new socket](/assets/images/blog/YYYY/MM/scalable-chat-livekit-websocket/chat-failover-dark.svg#only-dark){ loading=lazy }

## How we measured

Everything ran on one machine, so treat the absolute numbers as relative, not as a sizing guide: an AMD Ryzen 7 5700U laptop (8 cores, 16 threads, 62 GB of RAM) running the OpenVidu local deployment (LiveKit server 1.13.7), MongoDB and Redis in Docker, and Meet 3.11 backends built for production on Node.js 24.

**Load.** The browsers were Node.js processes using `@livekit/rtc-node`, each sending chat exactly as the Meet web app does, with the copy for the server addressed to the hidden participant or sent over the WebSocket. Every message carried its send time, so the senders measured how long the server took to confirm it.

**What we read from the backend.** CPU of the whole process (native threads included), memory (RSS), and the event loop delay from Node's `monitorEventLoopDelay`.

**The runs:**

1. **Meetings per replica**, hidden participant only: 10 to 200 meetings of two, with a measured window of 60 seconds.
2. **Throughput**, both designs finished, hardened and optimized the same way: one replica, 200 senders in 40 meetings of 5, from 50 to 500 messages per second in total, 45 seconds per point, the median of 2 or 3 runs.
3. **Chaos**, both designs: 20 meetings of two senders on two replicas, with four real browsers as witnesses, while we killed, stopped and froze a replica, cut the network between browsers and Meet, and paused or restarted Redis, MongoDB and LiveKit in the middle of a burst.
4. **A flood**: one modified client sending 1,000 messages per second.

## The numbers

### Throughput: half the CPU at every rate

![Meet replica CPU while saving the chat of 40 meetings of 5: the WebSocket uses 0.21, 0.55 and 0.83 cores at 50, 200 and 500 messages per second; the hidden participant 0.42, 1.15 and 1.73, with its event loop 99% busy at 500](/assets/images/blog/YYYY/MM/scalable-chat-livekit-websocket/cpu-transports-light.svg#only-light){ loading=lazy }
![Meet replica CPU while saving the chat of 40 meetings of 5: the WebSocket uses 0.21, 0.55 and 0.83 cores at 50, 200 and 500 messages per second; the hidden participant 0.42, 1.15 and 1.73, with its event loop 99% busy at 500](/assets/images/blog/YYYY/MM/scalable-chat-livekit-websocket/cpu-transports-dark.svg#only-dark){ loading=lazy }

| Messages/s | Hidden participant CPU | Confirmed p50 / p99 | WebSocket CPU | Confirmed p50 / p99 |
|---|---|---|---|---|
| 50 | 0.42 cores | 7 ms / 18 ms | 0.21 cores | 4 ms / 10 ms |
| 200 | 1.15 cores | 14 ms / 46 ms | 0.55 cores | 5 ms / 16 ms |
| 500 | 1.73 cores, loop 99% busy | 0.2 s / 1.2 s | 0.83 cores | 12 ms / 30 ms |

Both designs confirmed every message in these runs, but at very different costs. The WebSocket used about half the CPU of the hidden participant at every rate. At 500 messages per second the hidden participant's replica was saturated and its figures varied from run to run, with a median confirmation between 0.2 and 2.9 seconds. The WebSocket confirmed in 12 ms.

![p99 time until a message is confirmed as saved: the WebSocket takes 10, 16 and 30 ms at 50, 200 and 500 messages per second; the hidden participant 18 ms, 46 ms and 1.2 seconds](/assets/images/blog/YYYY/MM/scalable-chat-livekit-websocket/confirm-p99-light.svg#only-light){ loading=lazy }
![p99 time until a message is confirmed as saved: the WebSocket takes 10, 16 and 30 ms at 50, 200 and 500 messages per second; the hidden participant 18 ms, 46 ms and 1.2 seconds](/assets/images/blog/YYYY/MM/scalable-chat-livekit-websocket/confirm-p99-dark.svg#only-dark){ loading=lazy }

We optimized both before comparing them, and it showed. Grouped writes, among other changes, took the WebSocket at 500 messages per second from a median confirmation of 7.6 seconds to 12 ms, and the hidden participant from a third of the messages still unconfirmed at the end of the run to none.

### Idle meetings cost nothing

Most participants read far more than they write. With the socket opened at the first message, 200 meetings of two idle people cost the WebSocket replica 0.01 cores and 216 MB, against 0.03 cores and 273 MB when it opened at the join. The hidden participant pays for its LiveKit connection from the moment a meeting starts, whether anybody writes or not.

### A flood stays with the flooder

Before the per-sender limit, one client sending 1,000 messages per second got 11,717 of its messages stored through the WebSocket, each with its webhook to the integrator, while the other meetings were unaffected. With the limit, 374 were stored. The hidden participant went from 8,916 stored to 393, and from 27% of the other meetings' messages unconfirmed to none, but its replica still spends about 1.5 cores reading the messages it refuses.

### Crashes and restarts

The chaos runs lost and duplicated nothing with either design when a replica was killed, stopped or frozen, when the network was cut or reset, and when Redis or MongoDB were paused or restarted. Where they differ is how long saving stops:

- **A replica dies.** With the WebSocket, its browsers are saving again on another replica in about a second. With the hidden participant it takes about 30 seconds, because another replica waits for LiveKit to notice the departure.
- **LiveKit restarts.** The WebSocket joins nothing to the meeting, so it passed every run. The hidden participant needed the fix described above, after which saving resumed about 23 seconds after LiveKit was back.

## Why the WebSocket won

| | Hidden participant | WebSocket |
|---|---|---|
| CPU at 200 messages/s | 1.15 cores | 0.55 cores |
| Confirmed at 500 messages/s (p99) | 1.2 s, replica saturated | 30 ms |
| Cost of a saved meeting | one WebRTC connection, always | nothing until someone writes |
| A sender over the limit | about 1.5 cores on its replica | refused as its messages arrive |
| Saving resumes after a replica dies | about 30 s | about 1 s |
| Meet must reach the media server over WebRTC | yes | no |

The hidden participant was a design worth building. It kept permissions in LiveKit, and it taught us something about LiveKit's Node SDK that we could send upstream. But its cost grows with the number of meetings a replica holds, all of them inside one event loop, and its recovery depends on LiveKit's own departure detection. The WebSocket turns the copy into one small message on a socket that is already open: any replica takes it, the work per message is one write, and a dead replica is replaced by the next reconnection.

## Limits of these numbers

- **One machine.** LiveKit, MongoDB, Redis, the backend and the load generators shared 8 cores. On a real deployment the media server runs on its own node and the backend has the CPU to itself, so take the curves for their shape and the ratios between them, not their absolute values.
- **Chat only.** The participants sent no audio or video. A meeting's media adds nothing to the backend's work in either design, but it does compete for the media server's CPU.
- **The limit counts per replica.** Each replica counts in its own memory, with no Redis operation per message. A modified client that opens a socket on every replica is held to the limit once per replica; a legitimate client holds one.
- **Recovery can take longer behind one address.** Opening a socket counts against the API rate limit of its client address, so many participants behind one address reconnecting at once may be told to retry with backoff.

## Try it

The saved chat ships with OpenVidu Meet 3.11. A room saves its chat by default when it is created through the REST API, and the room wizard has a "Save the room's chat" toggle and a choice of what people who join see: nothing earlier, the meeting in progress or also earlier meetings.

- [Chat settings of a room](/meet/features/meetings/configuration.md), including how integrators can send system messages and receive every message through a webhook or an embedded event.
- [OpenVidu High Availability](/docs/self-hosting/deployment-types.md), for running several Meet replicas.
