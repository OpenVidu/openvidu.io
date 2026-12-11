---
title: "Local AI in video calls: what runs on your device in 2026"
draft: false
date:
  created: 2026-12-11
slug: local-ai-in-video-calls
description: >-
  Which AI in video calls runs on your device or your own servers in 2026:
  captions, summaries, noise removal and blur, with real numbers and licence traps.
cover_image: cover.png
categories:
  - AI
  - Technology
tags:
  - Local AI
  - Self-hosted
  - Privacy
  - Transcription
  - AI agents
  - WebRTC
  - LiveKit
authors:
  - patxi
---

# Local AI in video calls: what actually runs on your device in 2026

![AI features in a video call, some processed in the vendor's cloud and some on your own devices and servers](/assets/images/blog/YYYY/MM/local-ai-in-video-calls/cover.png "Local AI in video calls in 2026"){ .round-corners }

Every video call app now has AI. Zoom, Teams, Google Meet and Webex all caption what people say, write the meeting notes and translate. So in 2026 the useful question is no longer *whether* your calls use AI. It's **where that AI runs, who gets to hear the audio, and who pays per minute for it.** The surprise: a lot of it already runs locally, on the participant's device or on servers you own, and most of the rest can, with open models that are free for a company to use.

<!-- more -->

This post is the map we wish we'd had. We went through what the big vendors, the open-source projects and the developer platforms ship today. Then we sorted every AI feature by **where it can run**, collected the public performance numbers, and checked **whether the licences let a company run it for free**. That last check is where the surprises were.

## Table stakes vs the 2026 frontier

AI in video calls has split in two.

**The table stakes** are three features every major app now has:

- **Live captions.** Speech recognition turns what people say into text as they talk.
- **Meeting notes.** A large language model (LLM) reads the transcript and writes the summary, decisions and action items.
- **Translated captions.** Each participant reads the captions in their own language. Webex, for example, translates captions into more than 100 languages ([Webex Help Center :fontawesome-solid-external-link:{.external-link-icon}](https://help.webex.com/nhjwwfb/){:target="_blank"}).

Vendors no longer compete on having them, only on packaging: bundled in Zoom's paid plans, sold with Copilot licences at Microsoft, with Workspace editions at Google. And nearly all of it runs **in the vendor's cloud**.

**The frontier** is speech-to-speech translation that keeps your voice. You speak Spanish; your colleague in Berlin hears you in German, in a voice like yours. Google Meet made it generally available in February 2026 and in October expanded it to **63 languages in any combination** ([Google Workspace Updates :fontawesome-solid-external-link:{.external-link-icon}](https://workspaceupdates.googleblog.com/2026/10/real-time-speech-translation-in-google-Meet-expands-to-63-languages-with-automatic-language-detection.html){:target="_blank"}). Microsoft Teams has its Interpreter agent, with **20 hours per user per month** included in a Copilot licence ([Microsoft Learn :fontawesome-solid-external-link:{.external-link-icon}](https://learn.microsoft.com/en-us/microsoftteams/interpreter-agent-teams){:target="_blank"}). Zoom sells its own Voice Translator, Cisco's Translator Agent was still in controlled availability in October, and photorealistic avatars (Zoom, US customers first) and agents that act after the meeting are arriving too.

Look at the meters: 20 hours a month of interpretation at Microsoft, a 90-minute cap on Google Meet's base plans. Even the hyperscalers find cloud AI in calls too expensive to give away. That is the first reason local AI matters.

## The four places local AI runs in a video call

When people say "local AI", they can mean four different places. Each has its own models, numbers and limits, and none of them sends your media to a third party.

### 1. In the browser tab

The browser has run AI in your calls for years. Google Meet has done **background blur in the browser since 2020**, with a segmentation model of about 400 KB that labels every pixel as "person" or "background", in every frame ([Google Research :fontawesome-solid-external-link:{.external-link-icon}](https://research.google/blog/background-features-in-google-meet-powered-by-web-ml/){:target="_blank"}).

Language models are now possible there too. WebGPU frameworks such as WebLLM run small LLMs at roughly 70–80% of native speed on a laptop with a good GPU, and Chrome desktop ships built-in models for translation and summaries. With on-device speech recognition in Chrome as well, **translated captions computed entirely in a Chrome desktop tab** are feasible today. The catch: only in Chrome on desktop.

### 2. On the device and its NPU

Recent laptops have an NPU, a chip dedicated to AI. Windows Studio Effects uses it for background effects, eye contact, auto-framing and voice focus, **below the application**, so every app inherits them, browser calls included. The richer effects need a Copilot+ PC with a 40+ TOPS NPU ([Microsoft Support :fontawesome-solid-external-link:{.external-link-icon}](https://support.microsoft.com/en-us/windows/ai/ai-features/windows-studio-effects){:target="_blank"}). Nice when you have one; but an app can't count on its users having that hardware.

### 3. Inside the media pipeline

Some AI sits between the microphone and the encoder, and costs almost nothing:

- **Noise suppression.** A small network separates your voice from the dog and the keyboard. RNNoise uses about 3% of one laptop CPU core.
- **Neural packet-loss concealment.** When the network drops an audio packet, classic codecs repeat the last sound, which sounds robotic. Opus 1.5 instead *predicts* how your voice would have continued, and its **DRED** feature sends a compact backup of recent speech in every packet. Each costs about 1% of a CPU core, although libopus ships them switched off and an app has to turn them on ([Opus 1.5 demo :fontawesome-solid-external-link:{.external-link-icon}](https://opus-codec.org/demo/opus-1.5/){:target="_blank"}).

Because all of this happens before the audio is encrypted, it works with end-to-end encryption by design. Anything that touches every frame or every packet has to be fast, cheap and local. **Local AI in video calls isn't a niche idea: it's how the industry already does the hard real-time part.**

### 4. On your own servers

This is where things changed most. The generative stack (transcription, summaries, voice agents) now runs at production speed on hardware you control, next to your media server. It doesn't run on the participant's device, but the audio never reaches a third party either.

### The numbers side by side

| Workload | Open model | Hardware | Reported speed |
|---|---|---|---|
| Background blur | MediaPipe segmentation, ~400 KB | 2018 laptop, in the browser | 70 FPS for the full 720p pipeline |
| Noise suppression | RNNoise | Laptop CPU | ~3% of one core |
| Packet-loss concealment | Opus 1.5 Deep PLC, DRED | Laptop CPU | ~1% of one core each |
| Transcription | faster-whisper large-v2 | Consumer GPU (RTX 3070 Ti, 8 GB) | 13 minutes of audio in 16 seconds |
| Transcription on CPU | faster-whisper small | Desktop CPU (i7-12700K) | 13 minutes in 51 seconds |
| Streaming captions | Kyutai STT | One H100 GPU | 400 simultaneous streams |
| Meeting summary | 8B model, 4-bit | Server CPU, no GPU | ~28 tokens per second |
| Speech-to-speech conversation | Kyutai Moshi | GPU | ~200 ms response |

Sources: [Google Research :fontawesome-solid-external-link:{.external-link-icon}](https://research.google/blog/background-features-in-google-meet-powered-by-web-ml/){:target="_blank"}, [DeepFilterNet2 paper :fontawesome-solid-external-link:{.external-link-icon}](https://arxiv.org/pdf/2205.05474){:target="_blank"}, [Opus :fontawesome-solid-external-link:{.external-link-icon}](https://opus-codec.org/demo/opus-1.5/){:target="_blank"}, [faster-whisper :fontawesome-solid-external-link:{.external-link-icon}](https://github.com/SYSTRAN/faster-whisper){:target="_blank"}, [Kyutai :fontawesome-solid-external-link:{.external-link-icon}](https://kyutai.org/stt){:target="_blank"}, [Leaseweb :fontawesome-solid-external-link:{.external-link-icon}](https://blog.leaseweb.com/2026/04/05/amd-epyc-llm-inference-benchmark-cpu-vs-gpu/){:target="_blank"}, [Moshi paper :fontawesome-solid-external-link:{.external-link-icon}](https://arxiv.org/html/2410.00037v2){:target="_blank"}. All figures are the publishers' own, measured on their hardware.

Read the summary row again: **a meeting summary doesn't even need a GPU.** At that speed a server CPU writes a 600-token recap in about 20 seconds. Reading a long transcript first adds time that nobody has benchmarked yet, which is fine for a recap that arrives after the call, but not for a live assistant.

## What you can run locally for free (and the licence traps)

"Open model" doesn't always mean "free for your company". The restriction usually sits in the **weights**, not the code. Here is what we found, judging each option for commercial, self-hosted use:

| Feature | Free option you can run yourself | Where it runs | Verdict |
|---|---|---|---|
| Background blur | MediaPipe (Apache 2.0) | Browser | ✅ Free |
| Noise suppression | RNNoise, DeepFilterNet, DTLN | CPU or browser | ✅ Free |
| Packet-loss concealment | libopus 1.5 (BSD) | Endpoint or server CPU | ✅ Free |
| Live captions | Vosk (most models Apache 2.0; a few are non-commercial, so check yours), Whisper / faster-whisper (MIT) | CPU or GPU | ✅ Free |
| Meeting summaries | Qwen3, gpt-oss (Apache 2.0) via llama.cpp or Ollama | CPU (after the call) or GPU | ✅ Free |
| Translated captions | MADLAD-400 (Apache 2.0), Opus-MT (Apache 2.0 or CC-BY, per language pair) | CPU or browser | ✅ Free |
| Voice agents in the call | LiveKit Agents or Pipecat, with local STT, LLM and TTS (Kokoro) | CPU orchestration, GPU models | ✅ Free |
| Voice-preserving translation | Kyutai Hibiki (CC-BY), **French→English only** | GPU | ⚠️ Free with conditions |
| Photoreal AI avatars | MuseTalk 1.5 | 12–24 GB GPU | ⚠️ Free after a licence review |
| Eye contact, relighting | NVIDIA Maxine | GPU | 💰 Paid in production |
| Sign-language translation | none downloadable yet | — | ❌ No local option |

**The traps** we'd warn any product team about:

- **Non-commercial weights behind "open" models.** NLLB-200, the most popular "free translation model", is CC-BY-NC. So are Meta's Seamless translation models, Kyutai's multilingual Hibiki-Zero and F5-TTS voice cloning; XTTS-v2 ships under a non-commercial licence nobody can buy out any more, and Wav2Lip lip-sync forbids commercial use.
- **"Apache, with extra clauses."** Agora's TEN agent framework adds conditions that forbid deployments competing with Agora ([LICENSE :fontawesome-solid-external-link:{.external-link-icon}](https://github.com/TEN-framework/ten-framework/blob/main/LICENSE){:target="_blank"}).
- **Telemetry on by default.** pyannote (speaker diarization) and vLLM send usage data unless you switch it off. A "nothing leaves our servers" promise needs both turned off.
- **Regional exclusions.** Llama 3.2 Vision withholds its licence from companies based in the EU.

The honest summary: **everything per-frame and most per-meeting features are free to run yourself today. Voice-cloned translation and avatars are possible, with conditions.**

## Why where the AI runs matters

- **Privacy you don't have to take on trust.** Since Zoom's 2023 terms-of-service backlash, every vendor promises not to train on your calls. A promise is fine; not needing one is better. If the audio never reaches the vendor, there is nothing to promise.
- **End-to-end encryption.** Server-side AI can't hear encrypted media. Teams lists Microsoft 365 Copilot among the features unavailable in end-to-end encrypted meetings ([Microsoft Learn :fontawesome-solid-external-link:{.external-link-icon}](https://learn.microsoft.com/en-us/microsoftteams/teams-end-to-end-encryption){:target="_blank"}), and Zoom disables its AI features and live transcription when end-to-end encryption is on ([Zoom Support :fontawesome-solid-external-link:{.external-link-icon}](https://support.zoom.com/hc/en/article?id=zm_kb&sysparm_article=KB0065408){:target="_blank"}). AI on the participant's device works with E2EE; AI on your own servers removes the third party instead.
- **Regulation.** The EU AI Act has banned emotion recognition in workplaces and classrooms since February 2025. In the US, wiretap and biometric lawsuits target notetaker vendors that can access call audio, such as the class action against Otter.ai ([NPR :fontawesome-solid-external-link:{.external-link-icon}](https://www.npr.org/2025/08/15/g-s1-83087/otter-ai-transcription-class-action-lawsuit){:target="_blank"}). Keeping the processing in-house simplifies the data-flow story. This is not legal advice, but the trend is clear.
- **Cost.** Cloud AI in calls is metered everywhere. On the endpoint, local AI costs nothing per minute; on your own servers it's a fixed cost instead of a meter.

## The honest trade-offs

Local AI is not free to run even when its licence is. It moves the cost, and it has limits:

- **Hardware.** Endpoint AI spends someone's CPU, GPU or battery. In-browser LLMs need a capable GPU, and NPU effects need a laptop tier most participants don't have.
- **Browser fragmentation.** Chrome's built-in AI and the WebNN standard (the web's route to NPUs) aren't available in Firefox, Safari or on mobile yet, so browser features need a server fallback.
- **Quality varies.** Lightweight engines like Vosk run anywhere on a CPU, but Whisper-class models are generally more accurate when you have a GPU. Nobody has published a recent quality benchmark of small local models writing meeting summaries.
- **Top-end features.** The best multilingual, voice-preserving translation is still a cloud service. The only commercially usable open end-to-end model covers French to English only. A chain of open parts is possible, but nobody has published its end-to-end delay.
- **Servers are a real cost.** Self-hosting turns a per-minute bill into GPUs and operations. We found no sourced cloud-versus-self-hosted cost comparison, so we won't invent one: the meters above show the cloud cost is real, and the throughput figures suggest owned hardware amortizes well at scale.

## Where OpenVidu fits

OpenVidu is self-hosted, so the fourth place, your own servers, is built in. What you get depends on which product you use.

**[OpenVidu Meet](/meet/index.md)**, the ready-made meeting app, gives you:

- **[Live captions](/meet/features/meetings/live-captions.md)** transcribed by default with Vosk, a local open-source engine running on your own nodes, so the audio isn't sent to a speech-to-text vendor. Captions are on by default for new rooms and use English unless you configure another Vosk model for the deployment.
- **Two limits to know.** Live captions and [end-to-end encryption](/meet/features/meetings/e2e-encryption.md) can't be enabled in the same room, because the captions service can't decrypt the audio. And captions aren't available in local Meet deployments.
- **[Virtual backgrounds](/meet/features/meetings/virtual-background.md)**, blur or image, processed in each participant's browser.

**[OpenVidu Platform](/docs/index.md)**, for developers building their own app, gives you the pieces:

- **[Live captions](/docs/ai/live-captions.md)** from the Speech Processing agent, a Docker container on your nodes. The free OpenVidu COMMUNITY edition transcribes locally with **Vosk**: about 40 audio tracks at once on 8 vCPUs with its small models, in a dozen languages.
- **[Custom agents](/docs/ai/custom-agents.md)** built with the open LiveKit Agents framework, in Python or Node, where you plug in the local models from this post. Our team showed two examples: [controlling a call with hand gestures using MediaPipe in the browser](/blog/posts/2026/08/control-video-calls-with-gestures-free-ai.md), with no video sent to the cloud, and [a transcriber and summarizer agent](/blog/posts/2026/08/transcriber-summarizer-agent.md) that transcribes offline with Vosk. Its summaries use OpenAI or AWS today; swapping in a local LLM is the kind of change custom agents are for.
- **A GPU upgrade path.** When you need more accuracy or languages, OpenVidu PRO adds the Sherpa engine, including NVIDIA's Nemotron 3.5 model: 40 languages with automatic detection, about 15 tracks per NVIDIA T4 GPU.

## Conclusion

AI in video calls has split in two. The features everyone talks about (notes, voice translation, agents, avatars) mostly run in the vendor's cloud, behind meters. The features that make calls work at all (background effects, noise removal, packet-loss repair) already run on your device, because nothing else is fast enough. In 2026 open models have closed most of the gap in between: **transcription, summaries, translated captions and voice agents can run on hardware you control, mostly for free.** Licences, not technology, are where the remaining traps are.

So the question to ask your video platform isn't "do you have AI?" It's "**where does it run, and who can hear the audio?**"

If you want that answer to be "on our own servers", start by choosing the right layer: a ready-made meeting app with local captions built in, or a platform to build your own agents on. **[Compare OpenVidu Meet and OpenVidu Platform](/openvidu-meet-vs-openvidu-platform.md)** to see which one fits.
