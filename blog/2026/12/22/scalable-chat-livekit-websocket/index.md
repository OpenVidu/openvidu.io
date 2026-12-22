# Scaling chat in OpenVidu Meet: evaluating three transport strategies with LiveKit

Implementing a chat looks simple until it has to scale and survive failures in a high-availability deployment. In this post we explain the three strategies we considered to save the chat of every meeting in [OpenVidu Meet](https://openvidu.io/latest/meet/) 3.11, problems and solutions we found along the way, the results of our benchmarks and the one we implemented.

## How OpenVidu Meet builds on LiveKit

OpenVidu Meet is a finished videoconferencing application built on [LiveKit](https://livekit.io) , the open source WebRTC framework. LiveKit carries everything live: audio, video and the chat, which travels between browsers through its data channels.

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

Before measuring anything, this is what we expected from each one on paper:

|                             | REST call per message                                  | Hidden Participant                                                                                                                                            | WebSocket                                                                                                       |
| --------------------------- | ------------------------------------------------------ | ------------------------------------------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------- |
| What we expected to be good | the simplest to build; any replica answers any request | the backend receives the chat over the same data channel the participants use; LiveKit enforces the permissions; the server stores exactly what was delivered | one small message on a socket that is already open; any replica stores any message; nothing to hold per meeting |

> **How we measured**
>
> - **One laptop for everything**: an AMD Ryzen 7 5700U (8 cores, 16 threads) running the [OpenVidu local deployment](https://openvidu.io/latest/docs/self-hosting/local/index.md) (LiveKit 1.13.7), MongoDB, Redis and Meet 3.11 on Node.js 24.
> - **Simulated participants**: Node.js processes with `@livekit/rtc-node` sending chat exactly as the Meet web app does, without audio or video.
> - **What we read**: the backend's CPU, memory and event loop delay, and how long each message took to be confirmed as saved.
> - **Read the shape, not the absolute values**: everything shared the same 8 cores.

## Strategy 1: REST call per message

**We discarded the REST call before building it.** Every message anyone types would become a request to Meet's REST API, the same API integrators and the web app depend on, and each one would wait for a full HTTP request before being confirmed. To check it, we measured a minimal prototype, with 40 meetings of 5 people saving their chat through it while we called four endpoints of the same API:

Up to 50 messages per second the API barely notices. At 200, most endpoints are already about 10 times slower. At 500, a call that took 8 ms takes 14 seconds, and confirming a chat message takes 30. The cost is not the write but the check: a request carries no state, so each one verifies the token and asks LiveKit for the room and the participant again before storing the message.

## Strategy 2: Hidden Participant

This strategy turns the backend into another participant in the meeting. For each meeting that saves its chat, one Meet replica joins the LiveKit room with LiveKit's Node SDK ([`@livekit/rtc-node`](https://github.com/livekit/node-sdks) ) as a participant nobody sees, which only listens for chat messages.

Browsers add it to the recipients of their chat messages, so LiveKit's data channels forward it a copy of each one, with LiveKit's permissions applied. The replica stores the message in MongoDB and confirms it to the sender.

> **How is the replica selected?**
>
> The Hidden Participant is created by the replica that receives LiveKit's webhook for the meeting. Selection is based on webhook delivery, not on how busy each replica is.

### How many meetings one replica can save

Each saved meeting costs the backend one WebRTC connection, whatever its chat traffic. In our tests, with 10 to 200 meetings of two people, each sending one message every 5 seconds, we identified a performance bottleneck in `@livekit/rtc-node` 1.2.3, which became noticeable between 50 and 100 meetings: at 100, 67 of the 100 Hidden Participants could not even finish joining.

Digging deeper, we traced much of the overhead to internal logs being forwarded to JavaScript for every room, even when they weren't needed. Disabling this forwarding significantly reduced CPU usage in our tests.

We contributed the improvements upstream to help the LiveKit community:

- [livekit/node-sdks#793](https://github.com/livekit/node-sdks/pull/793) — avoids unnecessary log forwarding.
- [livekit/node-sdks#792](https://github.com/livekit/node-sdks/pull/792) — improves performance when joining and leaving thousands of rooms.

### Where it hit its limits

Even with the patch, three things kept counting against it. The numbers are in [Comparing both](#comparing-both).

- **Every meeting costs a connection.** Each saved meeting holds a WebRTC connection on one replica's single event loop, whether anyone writes or not, and needs a network path from Meet to the media server.
- **A media server restart could interrupt chat persistence.** The Hidden Participant could reconnect before the other participants, causing LiveKit to rebuild the room without Meet's settings. Handling this required additional lifecycle logic.
- **A crashed replica cannot be replaced immediately.** Its Hidden Participants disappear without notice, so another replica must wait for LiveKit to detect their departure before taking over.

## Strategy 3: WebSocket

Live delivery stays as it was: each browser also sends a copy of every message it writes, `{ messageId, text }`, over Meet's realtime WebSocket to one replica, which stores it and answers with the message id on the same socket. Nothing else happens per message:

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

## Comparing both

We built the Hidden Participant and the WebSocket, hardened and optimized both the same way, and measured them side by side: under load, with many meetings and when a replica dies.

Both rely on the same three pieces to lose nothing, with no message queue:

1. **An id per message.** The browser gives each message a UUID. MongoDB has a unique index on room, sender and message id and the server stores with an upsert, so a message stored twice is stored once and the integrator's `chatMessageReceived` webhook is sent at most once.
1. **A confirmation.** Once the message is in MongoDB, the server confirms its id to the sender. A failed write confirms nothing.
1. **A resend buffer in the browser.** Each browser keeps its unconfirmed messages in order, one on its way at a time, and sends it again every 5 seconds until it is confirmed.

Under load, a replica writes together the messages that arrive while its previous write is in flight, without waiting to form a group.

### How many meetings can one replica save?

One replica can save chat from around 300 meetings using the Hidden Participant approach, compared with about 1,000 using the WebSocket approach, before more than 1 in 100 messages takes over a second to save.

The Hidden Participant was consistent across three runs: at 400 meetings its event loop saturated and only 28% of messages were saved within the run. The WebSocket figure ranges from about 800 to 1,000: two runs kept 99% of messages within a second at 1,000 meetings and the third crossed the threshold there. At 1,500, the laptop generating the load was the bottleneck.

**The Hidden Participant pays for every meeting it joins, the WebSocket only for the messages it writes**: at 300 meetings the Hidden Participant used 1 CPU core and 900 MB, at 1,000 meetings the WebSocket 0.45 cores and 370 MB.

### Throughput: half the CPU at every rate

| Messages/s | Hidden Participant CPU    | Half / 99% saved within | WebSocket CPU | Half / 99% saved within |
| ---------- | ------------------------- | ----------------------- | ------------- | ----------------------- |
| 50         | 0.42 cores                | 7 ms / 18 ms            | 0.21 cores    | 4 ms / 10 ms            |
| 200        | 1.15 cores                | 14 ms / 46 ms           | 0.55 cores    | 5 ms / 16 ms            |
| 500        | 1.73 cores, loop 99% busy | 0.2 s / 1.2 s           | 0.83 cores    | 12 ms / 30 ms           |

Both confirmed every message. At 500 messages per second, the Hidden Participant's saturated replica varied between runs, with a median confirmation time of 0.2 to 2.9 seconds.

### Impact on the REST API

Neither of the two strategies sends chat messages through Meet's REST API, but both save them in the same Node.js process that serves it. We called the same four endpoints as in the REST prototype while each strategy saved the chat of 40 meetings of 5. With the WebSocket, every endpoint answered within 18 ms at every rate, independent of the chat traffic. With the Hidden Participant, they took 0.3 to 0.86 seconds at 500 messages per second, once its replica was saturated.

### What the whole system pays

The Hidden Participant also loads LiveKit: with two replicas saving 40 messages per second, LiveKit's CPU doubled, while MongoDB's stayed the same because both strategies write the same messages.

### Idle meetings and floods

- **Idle meetings cost the WebSocket almost nothing.** It opens a connection only when the first message arrives. As a result, 200 idle meetings with two participants use just 0.01 CPU cores and 200 MB of memory. The Hidden Participant maintains a LiveKit connection from the start of each meeting, using 0.12 cores and 520 MB for the same 200 idle meetings.
- **A flood mostly affects the client sending it.** A client sending 1,000 messages per second got about 300 of them stored with either strategy, and every other message was confirmed. Rejecting the excess cost 0.07 CPU cores with the WebSocket and 1.41 with the Hidden Participant, which must receive and read every message LiveKit forwards to it.

### When a replica dies

The chaos tests showed no message loss or duplication with either strategy when a replica was killed, stopped or frozen, the network was interrupted or reset, or Redis or MongoDB were paused or restarted.

Both strategies also recovered from LiveKit restarts, but differently. The WebSocket passed every test without joining the meeting. With the Hidden Participant, after the lifecycle fix, chat persistence resumed about 23 seconds after LiveKit came back.

The biggest difference appeared when a replica crashed. We tracked this scenario second by second in the final test: 40 participants across 20 meetings, each sending one message per second. One of the two replicas was killed 30 seconds into the test, affecting 20 of the 40 senders shown in the charts.

| Median of 3 runs                           | Hidden Participant  | WebSocket           |
| ------------------------------------------ | ------------------- | ------------------- |
| First message saved after the failure      | 20.4 s              | 0.8 s               |
| Backlog saved                              | 31.3 s              | 1.3 s               |
| Longest wait of a message                  | 25.0 s              | 1.3 s               |
| Surviving replica CPU, before and after    | 0.16 and 0.23 cores | 0.07 and 0.08 cores |
| Extra CPU in the first minute              | 4.0 CPU-seconds     | 1.4 CPU-seconds     |
| Surviving replica memory, before and after | 294 and 421 MB      | 177 and 194 MB      |
| LiveKit CPU before the failure             | 0.25 cores          | 0.13 cores          |
| Messages lost or duplicated                | 0                   | 0                   |

## Conclusion

We chose the WebSocket. Under the same conditions and on the same laptop, it consistently outperformed the Hidden Participant:

- **Capacity.** One replica saves about 1,000 meetings, compared with 300 for the Hidden Participant, using roughly half the CPU at every message rate.
- **The REST API.** Chat traffic does not affect its response times. With the Hidden Participant, the API slowed down once the replica became saturated. The REST-per-message approach made it unusable.
- **A dead replica.** Chat persistence resumes in about one second, rather than around 30.
- **The extremes.** Idle meetings and flooding clients add very little overhead.

For related configuration and deployment details, see:

- [OpenVidu Meet](https://openvidu.io/latest/meet/index.md), the self-hosted videoconferencing application this chat belongs to.
- [OpenVidu High Availability](https://openvidu.io/latest/docs/self-hosting/deployment-types/index.md), for running multiple Meet replicas.
