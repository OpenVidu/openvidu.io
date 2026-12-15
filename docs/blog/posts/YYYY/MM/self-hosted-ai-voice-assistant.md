---
title: Building a self-hosted AI voice assistant on an 8 GB GPU
draft: false
date:
  created: 2026-12-15
slug: self-hosted-ai-voice-assistant
description: How we built a self-hosted AI voice assistant that talks, uses its own computer and shares its screen in a WebRTC room, all on a laptop with an 8 GB GPU.
cover_image: poster-light.webp
categories:
  - AI
  - OpenVidu Platform
tags:
  - Voice agents
  - AI agents
  - Local AI
  - Self-hosted
  - WebRTC
  - LiveKit
authors:
  - carlosRuiz
---

# Building a self-hosted AI voice assistant on an 8 GB GPU

![Building a self-hosted AI voice assistant on an 8 GB GPU](/assets/images/blog/YYYY/MM/self-hosted-ai-voice-assistant/poster-light.webp#only-light){ .round-corners }
![Building a self-hosted AI voice assistant on an 8 GB GPU](/assets/images/blog/YYYY/MM/self-hosted-ai-voice-assistant/poster-dark.webp#only-dark){ .round-corners }

It is easy to build a voice assistant if you don't mind where your voice goes. You pick a speech API, a model API and a voice API, and somebody else's GPUs do the work. We wanted to know how far you can get without them: an assistant that runs on a single laptop, keeps up with a conversation, and does things for you while you watch.

We called it Jarvis. It lives in an OpenVidu room, so you talk to it from the browser over WebRTC, as in any other video call. When you ask for something that needs a computer, it uses its own, a container with a Linux desktop, and shares that screen with you if you want to see it. Speech recognition, language model and voice all run on one laptop with an 8 GB GPU, and a typical reply starts about two seconds after you stop talking.

In this post we show you what Jarvis can do, how it is built on top of OpenVidu and how to run it yourself.

<!-- more -->

## What Jarvis does

You open a web page, press a button and start talking. When Jarvis answers, the sphere in the middle of the screen moves with its voice:

![Jarvis introducing itself in a call: a glowing 3D sphere moves with its voice, with the subtitles below and the conversation on the right](/assets/images/blog/YYYY/MM/self-hosted-ai-voice-assistant/speaking-light.webp#only-light){ .round-corners loading=lazy }
![Jarvis introducing itself in a call: a glowing 3D sphere moves with its voice, with the subtitles below and the conversation on the right](/assets/images/blog/YYYY/MM/self-hosted-ai-voice-assistant/speaking-dark.webp#only-dark){ .round-corners loading=lazy }

This is one of our test conversations:

1. "Show me your screen, please." Jarvis' desktop appears in the call.
2. "Create a paint program in Python, open it, and draw a smiley face with it." Jarvis says "On it" and starts writing the code.
3. "Meanwhile, how many planets are there in the solar system?" It answers in under three seconds, with the task still running.
4. About a minute and a half after you asked, the paint program opens on its screen with a smiley face on the canvas. Jarvis checks that everything is in place and tells you it is done.

In another one we asked it for a calculator with a window and buttons, and to add 12 and 30 with it. It wrote the program, opened it and did the sum there, in front of us: 42.

It can also open websites and look things up for you. You can type instead of talking, interrupt it halfway through a sentence, or have the whole conversation in Spanish.

![Jarvis' desktop inside the call, with its browser open on openvidu.io, the finished task and its answer in the conversation](/assets/images/blog/YYYY/MM/self-hosted-ai-voice-assistant/desktop-light.webp#only-light){ .round-corners loading=lazy }
![Jarvis' desktop inside the call, with its browser open on openvidu.io, the finished task and its answer in the conversation](/assets/images/blog/YYYY/MM/self-hosted-ai-voice-assistant/desktop-dark.webp#only-dark){ .round-corners loading=lazy }

<video class="round-corners" src="/assets/videos/blog/YYYY/MM/self-hosted-ai-voice-assistant/demo.mp4" controls playsinline preload="metadata"></video>

Behind that conversation there are two agents. A conversation needs an answer within a couple of seconds, while a task can take minutes, so we split them.

The **voice agent** only talks. When you ask for something, it writes a description of the task and hands it to [Hermes Agent :fontawesome-solid-external-link:{.external-link-icon}](https://github.com/NousResearch/hermes-agent){:target="_blank"}, an open-source agent that lives in the container with the desktop and knows how to use a browser and a terminal. The voice agent stays free to keep talking to you, and tells you the result when it arrives.

## Where OpenVidu and WebRTC come in

Everything you hear and see in a conversation with Jarvis travels over WebRTC, the technology browsers use for real-time audio and video. That is why you can talk to it, and interrupt it, as you would with a person on a call.

OpenVidu is the server in the middle. It runs the room and carries the audio, the video, the screen shares and the text between everyone in it, so we did not have to build any of that. Each part of Jarvis joins the room as one more participant:

- **You**, from the browser. Your microphone goes out, and Jarvis' voice and screen come in.
- **The voice agent**, which listens to your audio and publishes its own.
- **Jarvis' screen**, which joins only when you ask to see it.

![You, the voice agent and Jarvis' screen are participants in an OpenVidu room, connected over WebRTC. Outside it, the voice agent sends tasks to Jarvis' computer, and both call the models over HTTP.](/assets/images/blog/YYYY/MM/self-hosted-ai-voice-assistant/architecture-light.svg#only-light){ loading=lazy }
![You, the voice agent and Jarvis' screen are participants in an OpenVidu room, connected over WebRTC. Outside it, the voice agent sends tasks to Jarvis' computer, and both call the models over HTTP.](/assets/images/blog/YYYY/MM/self-hosted-ai-voice-assistant/architecture-dark.svg#only-dark){ loading=lazy }

The chat, the live transcript and the progress of each task also go through the room, over WebRTC data channels. Only two things stay outside it and use plain HTTP: the tasks that the voice agent sends to Jarvis' computer, and the calls to the models.

The voice agent is written with [LiveKit Agents :fontawesome-solid-external-link:{.external-link-icon}](https://docs.livekit.io/agents/){:target="_blank"}, the framework OpenVidu supports for [custom agents](/docs/ai/custom-agents.md). This is how it plugs into OpenVidu.

### OpenVidu starts the agent for you

You give OpenVidu a Docker image and a file named `agent-jarvis.yaml`, and it starts the agent with the rest of the deployment:

```yaml
docker_image: openvidu-jarvis-agent:dev
enabled: true

# Our own settings: the agent reads them from this same file.
jarvis:
  language: "en"
  llm_base_url: "http://jarvis-llm:8080/v1"
  llm_model: "qwen4-35b-a3b"
```

### The user's token brings the agent in

Jarvis does not join every room. The token we give each user asks OpenVidu to send it to theirs, and tells it which language to speak:

```javascript
at.roomConfig = new RoomConfiguration({
  agents: [
    new RoomAgentDispatch({
      agentName: 'jarvis',
      metadata: JSON.stringify({ language }),
    }),
  ],
});
```

There is no extra service deciding when to start an agent. The user joins, and Jarvis joins after them. The docs call this [explicit dispatch](/docs/ai/openvidu-agents/agent-dispatch.md).

### The screen can only be a screen

When you ask to see Jarvis' desktop, the voice agent creates a token for it. The container then captures its display and publishes it as a regular screen share. An agent with a browser and a terminal should not get more access than it needs, so that token cannot hear the conversation or send messages:

```python
api.VideoGrants(
    room_join=True,
    room=room_name,
    can_publish=True,
    can_publish_sources=["screen_share"],
    can_subscribe=False,
    can_publish_data=False,
)
```

## Three models on one laptop

Jarvis needs three models, and all of them have open weights:

| Job | Model |
|---|---|
| Listen to you | Whisper large-v3-turbo |
| Think, and carry out the tasks | Qwen4-35B-A3B |
| Talk to you | Kokoro-82M |

We run them on a laptop with an RTX 5060 (8 GB) and 60 GB of RAM. The language model is bigger than the GPU, so [llama.cpp :fontawesome-solid-external-link:{.external-link-icon}](https://github.com/ggml-org/llama.cpp){:target="_blank"} keeps part of it in RAM and runs that part on the CPU. The voice agent and Hermes share it, and the conversation always goes first, so Jarvis can keep talking to you while it works.

With this setup, your voice, the transcripts and everything the model reads or writes stay on your machine. Jarvis does use the internet when a task needs it: the websites it visits and the search services it uses will see those requests.

## Run it yourself

The code is [on GitHub :fontawesome-solid-external-link:{.external-link-icon}](https://github.com/openvidu-labs/openvidu-voice-assistant){:target="_blank"}, under the Apache 2.0 licence.

You need Linux, Docker with Compose, an NVIDIA GPU with 7 GB of free memory, the NVIDIA Container Toolkit, 23 GB of free RAM and about 55 GB of disk. Then:

```bash
git clone https://github.com/openvidu-labs/openvidu-voice-assistant
cd openvidu-voice-assistant
scripts/models.sh          # once: 38 GB of models
scripts/demo.sh up local
```

Open `http://localhost:3000` and say hello. If the models do not fit on your machine, both scripts stop before downloading or starting anything and tell you what is missing.

Without a GPU you can run the same assistant on any OpenAI-compatible API. Put your endpoints and keys in `jarvis.local`, as the README explains, and start it with:

```bash
scripts/demo.sh up api
```

In that mode your voice and the pages Jarvis reads do go to those providers.

## What to do next

Jarvis is a demo, but the way it plugs into a call works for any agent: a support assistant that joins when the customer asks for help, or a note taker that shares what it is writing. You bring a Docker image and a YAML file, and OpenVidu takes care of starting it, sending it to the right room and carrying its audio and video.

**[Build your own agent for OpenVidu](/docs/ai/custom-agents.md)** takes you through it step by step, and you can try it with OpenVidu running [on your own laptop](/docs/self-hosting/local.md).

## Learn more

- [Building an AI agent for transcribing and summarizing audio calls](/blog/posts/2026/08/transcriber-summarizer-agent.md): a smaller agent, explained line by line. A good one to start with.
- [5 conversational AI app ideas you can build this weekend](/blog/posts/2026/06/5-conversational-ai-app-ideas.md): what else you can do with a voice in a room.
- [Agent dispatch in OpenVidu](/docs/ai/openvidu-agents/agent-dispatch.md): how to decide which rooms your agent joins.
