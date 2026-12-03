---
title: "Saving a LiveKit chat at scale: a hidden participant, not a WebSocket"
draft: false
date:
  created: 2026-12-03
slug: scalable-chat-livekit-hidden-participant
description: >-
  How OpenVidu Meet saves every chat message with a hidden LiveKit participant
  instead of a WebSocket relay, and the benchmarks behind the choice.
cover_image: poster-light.png
categories:
  - OpenVidu Meet
  - Research
tags:
  - WebRTC
  - LiveKit
  - Chat
  - Data channels
  - Node.js
  - MongoDB
  - Benchmarks
authors:
  - csantosm
---

# Saving a LiveKit chat at scale: a hidden participant, not a WebSocket

![Backend CPU while saving the chat of N meetings, rtc-node as published vs with the native log capture off](/assets/images/blog/YYYY/MM/scalable-chat-livekit-hidden-participant/poster-light.png#only-light "Saving the chat of hundreds of meetings"){ .round-corners }
![Backend CPU while saving the chat of N meetings, rtc-node as published vs with the native log capture off](/assets/images/blog/YYYY/MM/scalable-chat-livekit-hidden-participant/poster-dark.png#only-dark "Saving the chat of hundreds of meetings"){ .round-corners }

A meeting chat looks like the easiest feature of a video call app. Text goes in, text comes out. Then someone reloads the page and their messages are gone, a colleague joins ten minutes late and sees an empty panel, and the server that should have kept a copy restarts in the middle of the meeting. For <a href="/meet/">OpenVidu Meet</a> 3.11 we wanted the chat saved on the server, readable by whoever joins later, without making the live chat any slower.

<!-- more -->

!!! abstract "What's in this post"
    The two designs we measured for saving the chat of a LiveKit meeting: routing every message
    through the backend over a WebSocket, and letting the backend join each meeting as a hidden
    participant. Why the second one won, how it stays lossless across server replicas, the numbers
    from 36 benchmark runs, and the improvement to LiveKit's Node SDK we found on the way and
    sent upstream.

With one change to the LiveKit Node SDK, one Meet replica saved the chat of 200 meetings with under one CPU core, and a crashed replica lost no message. The WebSocket design turned out to be cheaper per message, and we still didn't pick it.

## What saving the chat has to guarantee

These were the requirements, and each one ruled something out:

- **People who join later see the history.** That means the server keeps every message, not the browsers.
- **Nothing is lost when someone reloads or a server dies.** A message is either saved or still pending in the sender's browser, never silently dropped.
- **Any number of Meet replicas.** OpenVidu High Availability runs several Meet backends behind a load balancer, sharing MongoDB and Redis. Whatever we build cannot assume one process.
- **Live delivery stays as fast as it was.** The chat already travelled between browsers through LiveKit's data channels, in a few milliseconds. Saving it must not add a hop to that path.
- **Permissions and encryption still hold.** Who can read and write the chat is enforced by LiveKit grants (`canPublishData`) and by sending each message only to the participants allowed to read it. Rooms with end-to-end encryption are never saved, because the server cannot read their messages.

## Option 1: send every message through the backend

The design everybody reaches for first: the browser sends its message to the backend, the backend stores it and pushes it to the other participants. Meet's backend already has a WebSocket channel to the browsers, so we built that version and measured it.

![The rejected design: browsers send each message to a Meet replica over a WebSocket, which stores it in MongoDB and publishes it through Redis so every replica can push it to its own sockets](/assets/images/blog/YYYY/MM/scalable-chat-livekit-hidden-participant/chat-websocket-light.svg#only-light){ loading=lazy }
![The rejected design: browsers send each message to a Meet replica over a WebSocket, which stores it in MongoDB and publishes it through Redis so every replica can push it to its own sockets](/assets/images/blog/YYYY/MM/scalable-chat-livekit-hidden-participant/chat-websocket-dark.svg#only-dark){ loading=lazy }

For every message, the replica that receives it inserts it in MongoDB, publishes it on a Redis channel (the recipients may be connected to another replica) and every replica pushes one copy to each of its local recipients. It works, and as the numbers below show, it is cheaper per message than what we chose.

We dropped it for reasons the latency numbers don't show. With a relay, every copy of every message crosses a Meet process, so a slow garbage collection, a deploy or a crashed replica pauses a chat that until then depended only on LiveKit. One message to a meeting of 50 becomes 50 pushes from our Node.js process, a fan-out LiveKit's SFU already does for every data packet. The replicas need Redis pub/sub between them only to reach a socket that lives in another process. And LiveKit stops seeing the chat at all, so revoking someone's right to read it in the middle of a meeting, which LiveKit enforces on its own data channel today, would become ours to build.

In an earlier round of tests, a prototype that used a REST call per message instead of a WebSocket was worse still: 91 ms at the median and 159 ms at p99 with 100 messages per second, and it collapsed at 200.

## Option 2: the backend joins the meeting as one more participant

LiveKit already does the hard part. It receives each chat message once and forwards it to every destination the sender names. So instead of putting the backend between the browsers, we made it one more destination.

![The chosen design: browsers send each message through LiveKit to the other participants and to a hidden participant held by a Meet replica, which stores it in MongoDB and confirms it to the sender](/assets/images/blog/YYYY/MM/scalable-chat-livekit-hidden-participant/chat-hidden-participant-light.svg#only-light){ loading=lazy }
![The chosen design: browsers send each message through LiveKit to the other participants and to a hidden participant held by a Meet replica, which stores it in MongoDB and confirms it to the sender](/assets/images/blog/YYYY/MM/scalable-chat-livekit-hidden-participant/chat-hidden-participant-dark.svg#only-dark){ loading=lazy }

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

Each browser adds `meet.chatStore` to the destinations of the chat messages it sends, next to the participants allowed to read them. LiveKit hands the hidden participant one copy of each message, it stores that copy in MongoDB and Meet confirms it to the sender. Being of the `agent` kind, LiveKit does not report the room as being recorded, as it would for a hidden participant of the default kind, and Meet leaves it out of its participant counts, lists and webhooks.

Browsers keep talking to each other through LiveKit; the backend receives a copy and never forwards one. Its work per message is one copy in, one write and one confirmation, whether the meeting has 2 people or 50. Whichever replica holds a meeting's hidden participant stores that meeting's messages, so MongoDB is the only state the replicas share. Permissions stay where they were: a participant without `chatWrite` cannot publish data at all, and one without `chatRead` is not a destination.

What it costs is one LiveKit connection per saved meeting, held inside a Node.js process. That is what the first experiment below measures.

## Making it lossless without a queue

A hidden participant can miss a message. It may join a moment after the first one is sent, the replica holding it may crash, and LiveKit tells it who a new participant is about two seconds after they join, so a message from a newcomer can arrive before the server knows who wrote it. We handle all of these with three small pieces and no message queue.

![Sequence: the sender sends message m1, the hidden participant cannot attribute it yet and drops it, the sender resends it after 5 seconds with the same id, it is stored and confirmed, and a late duplicate is ignored by the unique index](/assets/images/blog/YYYY/MM/scalable-chat-livekit-hidden-participant/chat-ack-resend-light.svg#only-light){ loading=lazy }
![Sequence: the sender sends message m1, the hidden participant cannot attribute it yet and drops it, the sender resends it after 5 seconds with the same id, it is stored and confirmed, and a late duplicate is ignored by the unique index](/assets/images/blog/YYYY/MM/scalable-chat-livekit-hidden-participant/chat-ack-resend-dark.svg#only-dark){ loading=lazy }

1. **An id per message.** The browser gives each message a UUID (`meet.messageId`, a text stream attribute). MongoDB has a unique index on room, sender and message id, and the server stores with an upsert, so the same message stored twice is stored once.
2. **A confirmation.** Once the message is in MongoDB, the server sends the sender a `meet_chat_message_saved` signal with its id.
3. **A resend buffer in the browser.** Each browser keeps its unconfirmed messages, in order, and sends them again to the hidden participant every 5 seconds until they are confirmed.

That is enough for a replica failure too. When the replica that holds a meeting's hidden participant dies, LiveKit notices the participant is gone and sends a `participant_left` webhook. Whichever replica receives it joins a new hidden participant, and the browsers' resend buffers deliver whatever was not confirmed in between.

![A replica fails: LiveKit notices its hidden participant is gone, another replica receives the participant_left webhook and joins a new one, and the browsers resend the unconfirmed messages to it](/assets/images/blog/YYYY/MM/scalable-chat-livekit-hidden-participant/chat-failover-light.svg#only-light){ loading=lazy }
![A replica fails: LiveKit notices its hidden participant is gone, another replica receives the participant_left webhook and joins a new one, and the browsers resend the unconfirmed messages to it](/assets/images/blog/YYYY/MM/scalable-chat-livekit-hidden-participant/chat-failover-dark.svg#only-dark){ loading=lazy }

There is no lease, heartbeat or Redis stream behind this: the webhook LiveKit already sends decides who rejoins, and the unique index absorbs the duplicates the resends produce.

## How we measured

Everything ran on one machine, so treat the absolute numbers as relative, not as a sizing guide: an AMD Ryzen 7 5700U laptop (8 cores, 16 threads, 62 GB of RAM) running the OpenVidu local deployment (LiveKit server 1.13.7), MongoDB and Redis in Docker, and one Meet 3.11 backend built for production on Node.js 24.

**Load.** The browsers were Node.js processes using `@livekit/rtc-node`, four or five participants per process, each sending chat exactly as the Meet web app does: a text stream on the `chat` topic, addressed to the other participants and to `meet.chatStore`, with a `meet.messageId` attribute. Every message carried its send time, so the receivers measured the delivery latency and the senders measured how long the server took to confirm it.

**What we read from the backend.** CPU of the whole process (native threads included), memory (RSS), and the event loop delay from Node's `monitorEventLoopDelay`, sampled every second. Every run had a warm-up of 20 to 30 seconds and a measured window of 60 seconds (100 in the crash test).

**Five experiments:**

1. **Meetings per replica.** 10 to 200 meetings saving their chat, two people each, one message every 5 seconds per person, and one person per meeting leaving and rejoining every 20 seconds.
2. **Throughput.** 20 meetings of 5 people, from 50 to 1,000 messages per second in total, with nothing saved, with the hidden participant and with the WebSocket design.
3. **Bigger meetings.** The same comparison with 4 meetings of 25 people.
4. **System messages.** 20 messages per second sent through the REST API to 10 meetings of 5 people.
5. **A crash.** Two replicas, 50 meetings, and the replica holding their hidden participants killed with `SIGKILL` in the middle of the run.

We ran experiments 1 and 2 twice for the hidden participant: with `@livekit/rtc-node` 1.2.3 exactly as published, and with one change to it, explained further down.

## The numbers

### 1. How many meetings one replica can save

This is the number that sizes a deployment: each saved meeting costs the backend one LiveKit connection, whatever its chat traffic.

![Backend CPU while saving the chat of 10, 50, 100 and 200 meetings: with rtc-node as published it reaches 1.3 cores and a saturated event loop at 100 meetings; with the log capture off it stays at 0.4 cores for 100 meetings and 0.95 for 200](/assets/images/blog/YYYY/MM/scalable-chat-livekit-hidden-participant/e1-cpu-light.svg#only-light){ loading=lazy }
![Backend CPU while saving the chat of 10, 50, 100 and 200 meetings: with rtc-node as published it reaches 1.3 cores and a saturated event loop at 100 meetings; with the log capture off it stays at 0.4 cores for 100 meetings and 0.95 for 200](/assets/images/blog/YYYY/MM/scalable-chat-livekit-hidden-participant/e1-cpu-dark.svg#only-dark){ loading=lazy }

With the log capture off, which is what Meet ships, the backend saved the chat of 200 meetings (400 people, 80 messages per second) with under one core: 0.95 cores and 940 MB, against 0.08 cores and 296 MB with 10 meetings. That's roughly 0.005 cores and 3 MB per extra meeting. 99.8% of the messages were confirmed within the run, with a p99 of 92 ms; up to 100 meetings the p99 stayed under 30 ms.

![p99 time until a message is confirmed as saved: about 14 ms up to 50 meetings and 27 ms at 100 with the log capture off; 16 seconds at 50 meetings and nothing confirmed at 100 and 200 meetings with rtc-node as published](/assets/images/blog/YYYY/MM/scalable-chat-livekit-hidden-participant/e1-ack-light.svg#only-light){ loading=lazy }
![p99 time until a message is confirmed as saved: about 14 ms up to 50 meetings and 27 ms at 100 with the log capture off; 16 seconds at 50 meetings and nothing confirmed at 100 and 200 meetings with rtc-node as published](/assets/images/blog/YYYY/MM/scalable-chat-livekit-hidden-participant/e1-ack-dark.svg#only-dark){ loading=lazy }

With `@livekit/rtc-node` 1.2.3 as published, the same backend fell over between 50 and 100 meetings:

| Meetings | CPU (cores) | Event loop p99 | Memory | Messages confirmed (p99) |
|---|---|---|---|---|
| 10 | 0.10 | 3 ms | 412 MB | 99.6% (14 ms) |
| 50 | 0.61 | 27 ms | 2,565 MB | 99.9% (16 s) |
| 100 | 1.30, loop 100% busy | 131 ms | 4,081 MB | none in 60 s |
| 200 | 1.39, loop 100% busy | 272 ms | 6,462 MB | none in 60 s |

At 100 meetings, 67 of the 100 hidden participants could not even finish joining. And yet the chat itself kept going: in every one of those runs the browsers received each other's messages within 3 to 8 ms (p99), because live delivery doesn't go through the backend. Only the saving fell behind, and the unconfirmed messages stayed in their senders' resend buffers.

### 2. Messages per second: where the WebSocket wins

Experiment 1 kept the chat realistic: 80 messages per second across 200 meetings is already a very chatty deployment. To compare the two designs message by message, we pushed 20 meetings of 5 people from 50 to 1,000 messages per second in total, far beyond what people type.

![Server CPU for the chat of 20 meetings of 5: the hidden participant uses 0.33 cores at 50 messages per second, 1.05 at 200 and saturates its event loop at 333; the WebSocket relay uses 0.08 cores at 50 and 0.48 at 1,000](/assets/images/blog/YYYY/MM/scalable-chat-livekit-hidden-participant/e2-cpu-light.svg#only-light){ loading=lazy }
![Server CPU for the chat of 20 meetings of 5: the hidden participant uses 0.33 cores at 50 messages per second, 1.05 at 200 and saturates its event loop at 333; the WebSocket relay uses 0.08 cores at 50 and 0.48 at 1,000](/assets/images/blog/YYYY/MM/scalable-chat-livekit-hidden-participant/e2-cpu-dark.svg#only-dark){ loading=lazy }

Here the WebSocket relay is clearly cheaper. At 200 messages per second it used 0.19 cores against 1.05 for the hidden participant, and it handled 1,000 messages per second with under half a core and confirmations in 9 ms (p99). The hidden participant's event loop saturated around 330 messages per second: from there on, confirmations fell seconds behind while the browsers kept chatting.

| Messages/s | Hidden participant CPU | Confirmed (p99) | WebSocket CPU | Confirmed (p99) |
|---|---|---|---|---|
| 50 | 0.33 cores | 22 ms | 0.08 cores | 5 ms |
| 200 | 1.05 cores | 48 ms | 0.19 cores | 5 ms |
| 333 | 1.61 cores, loop 100% busy | 7 s (97% within the run) | 0.24 cores | 5 ms |
| 500 | 1.80 cores, loop 100% busy | 34% within the run | 0.29 cores | 5 ms |
| 1,000 | not measured | | 0.48 cores | 9 ms |

At these rates the log capture made almost no difference (1.14 against 1.05 cores at 200 messages per second): its cost grows with the number of rooms a process holds, not with the messages.

A CPU profile of the backend at 200 messages per second shows where each message goes. The main thread was busy 70% of the time, and native threads added another 0.35 cores. Of the busy time, about a quarter is the MongoDB write (driver, Mongoose and BSON), about an eighth is the confirmation, an HTTP call to LiveKit's server API with a freshly signed token for every message, and another eighth is decoding the FFI events that carry the messages. Saving costs LiveKit too, which delivers one more copy of every message and serves one API call per confirmation: its CPU went from 0.35 cores with nothing saved to 1.16 cores while saving the same 200 messages per second. Batching confirmations, instead of one API call per message, is the obvious next step.

What the WebSocket does not change is the live path. With nothing saved, LiveKit delivered every message to the other four people of the meeting in 3 ms (p99) at every rate we tried; the relay added 2 to 6 ms to that, and the hidden participant added between 1 and 10 ms as it approached saturation on this shared machine.

![Live delivery between participants, p99: 3 ms with nothing saved at every rate, 4 to 13 ms with the hidden participant saving, 5 to 9 ms with the WebSocket relay](/assets/images/blog/YYYY/MM/scalable-chat-livekit-hidden-participant/e2-delivery-light.svg#only-light){ loading=lazy }
![Live delivery between participants, p99: 3 ms with nothing saved at every rate, 4 to 13 ms with the hidden participant saving, 5 to 9 ms with the WebSocket relay](/assets/images/blog/YYYY/MM/scalable-chat-livekit-hidden-participant/e2-delivery-dark.svg#only-dark){ loading=lazy }

### 3. Bigger meetings

Bigger meetings shift the balance only in the delivery latency, not in the CPU. With 4 meetings of 25 people at 50 messages per second, each message has 24 recipients: the relay's p99 delivery went up to 30 ms, against 14 ms through LiveKit with the hidden participant saving. At 200 messages per second in those meetings, 50 per meeting, saving saturated this machine and live delivery slowed down to 404 ms at p99 (9 ms with nothing saved); at 312 messages per second only 63% of the deliveries arrived within the run. LiveKit, the backend and the load generators were competing for the same 8 cores, but the direction is clear. No real meeting of 25 people writes 50 messages per second, but it marks where this design stops: per message, it's the more expensive of the two.

We kept it anyway. For a meeting chat the axis that grows is the number of meetings, not the messages per second, and experiment 1 showed the property we care about most: with the backend in trouble, people could still talk, as long as the media server itself had CPU to spare.

### 4. System messages through the REST API

Meet 3.11 also lets an integrator post a notice to a meeting's chat with `POST /api/v1/meetings/{roomId}/chat/messages`. That message doesn't come from a browser, so the backend stores it and sends it to the participants who can read the chat as a server signal. At 20 requests per second to 10 meetings of 5, the REST call answered in 17 ms (p50) and 22 ms (p99), and the five participants of the meeting received the message 16 ms (p50) and 21 ms (p99) after the request was sent. All 1,157 messages reached all 5 participants.

### 5. A replica crashes

Two replicas, 50 meetings of 2 people sending 50 messages per second in total, and the replica holding all 50 hidden participants killed with `SIGKILL` 25 seconds into the run. The browsers resent unconfirmed messages every 5 seconds, as Meet's web app does.

![Messages confirmed per second around the crash: confirmations stop when replica 1 is killed, resume about 20 seconds later when replica 2 has rejoined the 50 meetings, peak at 350 per second while the resent backlog is saved, and return to the sending rate](/assets/images/blog/YYYY/MM/scalable-chat-livekit-hidden-participant/e4-failover-light.svg#only-light){ loading=lazy }
![Messages confirmed per second around the crash: confirmations stop when replica 1 is killed, resume about 20 seconds later when replica 2 has rejoined the 50 meetings, peak at 350 per second while the resent backlog is saved, and return to the sending rate](/assets/images/blog/YYYY/MM/scalable-chat-livekit-hidden-participant/e4-failover-dark.svg#only-dark){ loading=lazy }

Confirmations stopped for about 20 seconds: the time LiveKit took to decide that the killed process's participants were gone and send their `participant_left` webhooks. The second replica then joined the 50 meetings within 4 seconds, and the resend buffers delivered the backlog, which was saved within another 7. Every one of the 4,991 messages sent during the run was saved, the slowest 28 seconds after it was written. Meanwhile the chat itself never noticed: live delivery stayed at 2 ms (p50) and 3 ms (p99) the whole time.

## What we found in the LiveKit Node SDK, and sent upstream

The first time we pushed the hidden participant to a hundred meetings, the backend's CPU went up much faster than its work did, and the event loop delay with it. Looking into it took us below our own code: most of what the process handled were events from LiveKit's native layer that nothing consumed.

`@livekit/rtc-node` wraps LiveKit's Rust SDK through an FFI layer. When it starts that layer, it asks it to capture the native logs and hand them to JavaScript (`captureLogs`, on by default since the SDK's first commit). In capture mode the Rust logger accepts every record down to trace level, including libwebrtc's dump of each data channel packet, and each one crosses into JavaScript as an event, is decoded and is delivered to every room the process holds. The SDK has no handler for those events, so all of them are discarded. In the measurements we attached to the pull request, 10 rooms forwarded about 51,000 log records in 17 seconds, and a process holding 100 rooms handled about 7,000 events per second.

For most applications that cost goes unnoticed: an agent or a bot usually holds one room per process. A backend that holds one room per meeting is the case where it adds up, because every room receives the events of all the others.

The change is one argument: initialize the FFI layer without capturing logs. Native logs then go to the standard Rust logger, so `RUST_LOG` controls them again. We sent it to LiveKit as [livekit/node-sdks#793 :fontawesome-solid-external-link:{.external-link-icon}](https://github.com/livekit/node-sdks/pull/793){:target="_blank"}, together with [#792 :fontawesome-solid-external-link:{.external-link-icon}](https://github.com/livekit/node-sdks/pull/792){:target="_blank"}, which stops routing events to a room after the server disconnects it, something a long-lived process that joins and leaves thousands of rooms runs into. Until a release includes them, Meet applies the first one as a `pnpm` patch and works around the second in its own code.

The first experiment above is that change measured: the same backend, the same load, one argument apart. With 50 meetings the published default needed 0.61 cores and 2,565 MB where the change needs 0.21 cores and 471 MB, and from 100 meetings on the published default could not keep up at all.

## Limits of these numbers

- **One machine.** LiveKit, MongoDB, Redis, the backend and the load generators shared 8 cores. On a real deployment the media server runs on its own node and the backend has the CPU to itself, so take the curves for their shape and the ratios between them, not their absolute values.
- **Chat only.** The participants sent no audio or video. A meeting's media adds nothing to the backend's work, because the hidden participant subscribes to nothing, but it does compete for the media server's CPU.
- **The WebSocket relay is a lower bound.** We wrote the bare minimum: no authentication per message, no permission checks, no ordering, no reconnection. A production version would cost more than what we measured.
- **A crash takes as long as LiveKit takes to notice it.** The replica that takes over joins as soon as the `participant_left` webhook arrives, which for a process killed without closing its connection is LiveKit's own departure detection. We chose not to shorten it with a heartbeat of our own: the browsers' resend buffers already cover the gap.

## Try it

The saved chat ships with OpenVidu Meet 3.11. A room saves its chat by default when it is created through the REST API, and the room wizard has a "Save the room's chat" toggle and a choice of what people who join see: nothing earlier, the meeting in progress or also earlier meetings.

- [Chat settings of a room](/meet/features/meetings/configuration.md), including how integrators can send system messages and receive every message through a webhook or an embedded event.
- [Deployment requirements for saving the chat](/meet/deployment/overview.md): the Meet server must reach the media nodes over WebRTC.
- [OpenVidu High Availability](/docs/self-hosting/deployment-types.md), for running several Meet replicas.
