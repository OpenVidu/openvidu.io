---
title: "AI in video calls in 2026: what you can run yourself, for free"
draft: true
date:
  created: 2026-12-15
slug: ai-in-video-calls-2026
description: >-
  Captions, summaries, voice translation, avatars, noise removal: the AI in
  today's video calls, which features you can run locally for free, and where
  the cloud still wins.
cover_image: cover.png
categories:
  - AI
  - Technology
tags:
  - Local AI
  - Self-hosting
  - Privacy
  - Transcription
  - Translation
  - MCP
  - WebRTC
  - LiveKit
authors:
  - patxi
---

# AI in video calls in 2026: what every app does, and what you can run yourself for free

![AI features in a video call, some processed in the cloud and some on your own hardware](/assets/images/blog/2026/12/ai-in-video-calls-2026/cover.png "AI in video calls in 2026"){ .round-corners }

Every video call app now has AI. Zoom, Teams, Google Meet and Webex all write your meeting notes, caption what people say and translate it. So the interesting question in 2026 is no longer *whether* your video calls use AI. It's **where that AI runs, who gets to hear the audio, and how much you pay per minute for it.** The good news: most of these features now have open models you can run on your own servers, or even in the participant's browser, without paying anyone.

<!-- more -->

This post is the map we wish we'd had. We went through what the big vendors, the open-source projects and the developer platforms are shipping. For each AI feature in a video call we checked what it actually does and which open models can do the same job. Then we checked **whether their licences let a company run them for free.** That last part is where the surprises were.

## The table stakes: what every video app does with AI

Three features have become standard in two years:

- **Live captions.** Speech recognition turns what people say into text as they talk. Before AI, that took a human captioner.
- **Meeting notes.** A large language model (LLM) reads the transcript and writes the summary, decisions and action items that someone used to type up.
- **Translated captions.** Machine translation lets each participant read the captions in their own language. Webex, for example, translates 13 spoken languages into more than 100 ([Webex :fontawesome-solid-external-link:{.external-link-icon}](https://webex.com/ai-assistant.html){:target="_blank"}).

Vendors no longer compete on whether they have these features. They compete on packaging. Zoom bundles them into paid plans, Microsoft sells them with Copilot licences, Google with Workspace editions, and Cisco gives its assistant away on Webex Meetings sites. Nearly all of it runs **in the vendor's cloud**.

## The 2026 frontier: your voice in another language

The headline feature this year is **speech-to-speech translation that keeps your voice**. You speak Spanish; your colleague in Berlin hears you in German, in a voice that sounds like yours.

- **Google Meet** made it generally available in February 2026, and on 22 October expanded it to **63 languages in any combination** ([Google Workspace Updates :fontawesome-solid-external-link:{.external-link-icon}](https://workspaceupdates.googleblog.com/2026/10/real-time-speech-translation-in-google-Meet-expands-to-63-languages-with-automatic-language-detection.html){:target="_blank"}).
- **Microsoft Teams** has its Interpreter agent, with **20 hours per user per month** included in a Copilot licence ([Microsoft Learn :fontawesome-solid-external-link:{.external-link-icon}](https://learn.microsoft.com/en-us/microsoftteams/interpreter-agent-teams){:target="_blank"}).
- **Cisco and Zoom** have their own versions announced or in beta.

Two other frontiers are moving fast. **Agents** carry decisions out of the meeting: Zoom's ZoomMate updates records and books follow-ups in Salesforce, Jira or ServiceNow, and Zoom now exposes 40+ apps to its agents through the Model Context Protocol (MCP). **Synthetic presence** is arriving too: Zoom has announced photorealistic avatars alongside its own deepfake detection. The same vendor offers the synthetic face and the tool to catch it.

Notice the meters: 20 hours of interpretation a month at Microsoft, a 90-minute cap on Google Meet's base plans, and reportedly an add-on at Webex after 50 minutes a month. Even the hyperscalers find cloud AI in calls too expensive to give away.

## The AI you never notice: inside the audio and video

There's a second, quieter layer of AI that has been running in your calls for years, **on your own device**:

- **Background blur and replacement.** A segmentation model labels every pixel as "person" or "background", in every frame. Google Meet has done this in the browser since 2020 with a model of just 400 KB ([Google Research :fontawesome-solid-external-link:{.external-link-icon}](https://research.google/blog/background-features-in-google-meet-powered-by-web-ml/){:target="_blank"}).
- **Noise suppression.** A network trained on speech separates your voice from the dog, the keyboard and, in newer models, the colleague talking behind you. RNNoise uses about 3% of a laptop CPU core.
- **Neural packet-loss concealment.** When the network drops an audio packet, classic codecs repeat the last sound and fade out, which sounds robotic. A small neural network instead *predicts* how your voice would have continued. Opus 1.5 ships this, along with **DRED**, which sends a compact backup of the last second of speech in every packet. Each costs about 1% of a CPU core ([Opus 1.5 demo :fontawesome-solid-external-link:{.external-link-icon}](https://opus-codec.org/demo/opus-1.5/){:target="_blank"}).
- **Eye contact and framing.** Windows Studio Effects redraws your eyes so you appear to look into the lens, and room cameras follow whoever is speaking.

These run locally for a simple reason: anything that touches every frame or every audio packet has to be fast and cheap, and must work before the media is encrypted. They are proof that **local AI in video calls is not a niche idea. It's how the industry already does the hard real-time part.**

## Less obvious uses worth knowing

Beyond meeting notes, AI in video calls is doing things that would have sounded like science fiction a few years ago:

- **Clinical scribes in telehealth.** The AI listens to the doctor–patient conversation and drafts the clinical note. Microsoft reports over 100,000 clinicians using Dragon Copilot.
- **Vital signs from the camera.** Tiny colour changes in the skin, invisible to you, reveal heart and breathing rate.
- **Accent conversion and voice anonymization.** Your words stay the same, but your voice or accent changes in real time. Call centres use it; whistleblowers and journalists need it.
- **Sign language.** Recognition turns signing into text, and avatars sign live streams.
- **Video-calling an AI.** Tavus and HeyGen let users talk to a photorealistic AI face over WebRTC, and robots can be operated remotely over the same calls.
- **Deepfake defence.** In 2024 an employee at Arup transferred about **$25.6 million** after a video call in which the "CFO" and every colleague were deepfakes ([Fortune :fontawesome-solid-external-link:{.external-link-icon}](https://fortune.com/europe/2024/05/17/arup-deepfake-fraud-scam-victim-hong-kong-25-million-cfo/){:target="_blank"}). Detecting synthetic participants is now a product category.

And one gap nobody fills yet: we found **no product that describes a shared screen aloud for blind attendees**, live. A vision-language model watching the screen-share track could do it.

## Where the AI runs: four places in a video call

When people say "local AI", they can mean four different places:

1. **The browser tab.** WebAssembly and WebGPU run models next to the call. Chrome desktop even ships built-in models for translation and summaries, and on-device speech recognition since version 139.
2. **The device and its operating system.** NPU chips power camera and microphone effects for every app, if your laptop is recent enough (Copilot+ PCs need 40+ TOPS).
3. **The media pipeline.** Neural audio processing inside the codec, as described above.
4. **Your own servers.** The full generative stack of transcription, summaries and voice agents on hardware you control, next to your media server.

The fourth place is where things changed most. Some numbers from public sources:

| Workload | Open model | Hardware | Reported speed |
|---|---|---|---|
| Transcription | faster-whisper large-v2 | Consumer GPU (RTX 3070 Ti, 8 GB) | 13 minutes of audio in 16 seconds |
| Transcription on CPU | faster-whisper small | Desktop CPU | 13 minutes in 51 seconds |
| Streaming captions | Kyutai STT | One H100 GPU | 400 simultaneous streams |
| Meeting summary | 8B model (4-bit) or gpt-oss-20b | Server CPU, no GPU | ~26–28 tokens per second |
| Speech-to-speech conversation | Kyutai Moshi | GPU | ~200 ms response |

Sources: [faster-whisper :fontawesome-solid-external-link:{.external-link-icon}](https://github.com/SYSTRAN/faster-whisper){:target="_blank"}, [Kyutai :fontawesome-solid-external-link:{.external-link-icon}](https://kyutai.org/stt){:target="_blank"}, [Leaseweb :fontawesome-solid-external-link:{.external-link-icon}](https://blog.leaseweb.com/2026/04/05/amd-epyc-llm-inference-benchmark-cpu-vs-gpu/){:target="_blank"}, [Moshi paper :fontawesome-solid-external-link:{.external-link-icon}](https://arxiv.org/html/2410.00037v2){:target="_blank"}.

Read that summary row again: **a meeting summary doesn't even need a GPU.** At that speed a server CPU writes a 600-token recap in about 20 seconds. Reading a long transcript first adds time that nobody has benchmarked yet, which is fine for a recap that arrives after the call.

## What you can run locally for free (and the licence traps)

"Open model" doesn't always mean "free for your company". The restriction usually sits in the **weights**, not the code. Here is what we found, judging every option for commercial self-hosted use:

| Feature | Free option you can run yourself | Where it runs | Verdict |
|---|---|---|---|
| Background blur | MediaPipe (Apache 2.0) | Browser | ✅ Free |
| Noise suppression | RNNoise, DeepFilterNet (CPU); DTLN (browser) | CPU or browser | ✅ Free |
| Neural packet-loss concealment | libopus 1.5 (BSD) | Endpoint or server CPU | ✅ Free |
| Live captions | Vosk (check each language pack's licence), Whisper / faster-whisper (MIT) | CPU or GPU | ✅ Free |
| Meeting summaries | Qwen3, gpt-oss (Apache 2.0) via llama.cpp or Ollama | CPU (after the call) or GPU | ✅ Free |
| Translated captions | Opus-MT, MADLAD-400 (Apache 2.0); Bergamot in Firefox | CPU or browser | ✅ Free |
| Voice agents in the call | LiveKit Agents or Pipecat + local STT, LLM and TTS (Kokoro) | CPU orchestration, GPU models | ✅ Free |
| Screen description | SmolVLM2, about 0.5 s per image | CPU | ⚠️ Free (licence to confirm), basic quality |
| Voice-preserving translation | Kyutai Hibiki (CC-BY), **French→English only**; or a chain of Canary + MADLAD + Qwen3-TTS | GPU | ⚠️ Free with conditions |
| Photoreal AI avatars | MuseTalk 1.5, SoulX-FlashHead | 12–24 GB GPU | ⚠️ Free after a licence review |
| Eye contact, relighting | NVIDIA Maxine | GPU | 💰 Paid in production |
| Sign-language translation | none downloadable yet | | ❌ No local option |

**The traps** we'd warn any product team about:

- **Non-commercial weights behind "open" models.** NLLB-200, the most popular "free translation model", is CC-BY-NC. So are Meta's Seamless translation models, Kyutai's multilingual Hibiki-Zero, XTTS-v2 and F5-TTS voice cloning, and Wav2Lip lip-sync. LivePortrait is MIT, but bundles non-commercial face detectors.
- **"Apache, with extra clauses."** Agora's TEN agent framework adds conditions that forbid deployments competing with Agora ([LICENSE :fontawesome-solid-external-link:{.external-link-icon}](https://github.com/TEN-framework/ten-framework/blob/main/LICENSE){:target="_blank"}).
- **Telemetry on by default.** pyannote (speaker diarization) and vLLM send usage data unless you switch it off. A "nothing leaves our servers" promise needs both turned off.
- **Regional exclusions.** Llama 3.2 Vision withholds its licence from companies based in the EU.

The honest summary: **everything per-frame and most per-meeting features are free to run yourself today. Voice-cloned translation and avatars are possible, with conditions. The cloud still leads at the very top end.**

## A new idea: ask your meetings questions

Here's a use case that is quietly taking off. You connect an AI assistant to your meeting archive through **MCP** and simply ask:

- *"What did we decide about the pricing change?"*
- *"Who proposed moving the launch to March?"*
- *"Explain the reasoning behind that decision."*
- *"What did we say about the API across the last five meetings?"*

The assistant searches the transcripts and answers, citing who said it and when. Fireflies, Otter, Granola, Fathom, Read AI, tl;dv, Circleback and Zoom all ship MCP servers for this ([Fireflies MCP docs :fontawesome-solid-external-link:{.external-link-icon}](https://docs.fireflies.ai/mcp-tools/overview){:target="_blank"}). Two weaknesses show up though. **Questions across meetings** are poorly served: Fireflies, for instance, returns only summaries, not transcript passages, across meetings. **Speaker attribution** fails on mixed recordings: in one comparison, a tool merged two speakers and gave every guest a colleague's name.

The second problem has a clean fix if you own the media server. A video platform already knows **which participant published each audio track**. Transcribe each track separately and "who said this?" becomes a fact, not a guess, with no voiceprints involved. That matters legally too: Fireflies faces class actions alleging its speaker recognition created voiceprints of people who never signed up.

A fully local version can be built today on OpenVidu Platform from free parts:

1. **Record each participant's track** (OpenVidu's Egress can record [individual tracks](/docs/reference/egress.md)).
2. **Transcribe** with faster-whisper or Vosk, keeping word timestamps.
3. **Index** the transcript chunks with an open embedding model such as Qwen3-Embedding.
4. **Answer** with a local LLM such as gpt-oss or Qwen3.
5. **Expose it** through a small MCP server that checks each user's permission per meeting.

We found no open-source, multi-user MCP server over a video platform's recordings. It's a gap someone will fill.

## Why where the AI runs matters

Four reasons, each with evidence:

- **Privacy you don't have to take on trust.** Every vendor now promises not to train on your calls, after Zoom's 2023 terms-of-service backlash. A promise is fine; not needing one is better. If the audio never reaches the vendor, there's nothing to promise.
- **End-to-end encryption.** Server-side AI can't hear encrypted media. Teams doesn't support Facilitator or Copilot in end-to-end encrypted meetings ([Microsoft Learn :fontawesome-solid-external-link:{.external-link-icon}](https://learn.microsoft.com/en-us/microsoftteams/facilitator-teams){:target="_blank"}), and according to university IT guides, Zoom disables AI Companion and live transcription when E2EE is on. AI on the participant's device works with E2EE; AI on your own servers removes the third party instead.
- **Regulation.** The EU AI Act has banned emotion recognition in workplaces and classrooms since February 2025. In the US, wiretap and biometric lawsuits target notetaker vendors that can access call audio. The Otter.ai class action is one. Keeping the processing in-house simplifies the story. This is not legal advice, but the trend is clear.
- **Cost.** Cloud AI in calls is metered everywhere. Local AI on the endpoint costs nothing per minute; on your own servers it's a fixed cost rather than a per-minute meter.

## Where the cloud still wins

To be fair:

- **Top-end quality.** The best multilingual voice-preserving translation is still a cloud service. The only commercially usable open end-to-end model covers French to English only. A chain of open parts is possible, but nobody has published its end-to-end delay.
- **Hardware.** Local AI moves the cost onto someone's CPU, GPU or battery. NPU effects need recent laptops, and in-browser models need a good GPU.
- **Browser fragmentation.** Chrome's built-in AI and the WebNN standard aren't available everywhere yet, so browser features need a server fallback.
- **Engine quality varies.** Lightweight engines like Vosk run anywhere on a CPU, but Whisper-class models are generally more accurate when you have a GPU.

## Where OpenVidu fits

OpenVidu is a self-hosted video platform, so the "your own servers" option is built in:

- **[OpenVidu Meet](/meet/index.md)** gives you ready-made video meetings with [live captions](/meet/features/meetings/live-captions.md) transcribed by default with Vosk, a local, open-source engine running on your own nodes. One limit to know: in Meet, live captions and end-to-end encryption can't be enabled in the same room.
- **[OpenVidu Platform](/docs/index.md)** is compatible with the LiveKit API, so you can build agents like the ones in this post with the open LiveKit Agents framework and plug in local models. Our team showed two examples: [controlling calls with gestures using MediaPipe in the browser](/blog/posts/2026/08/control-video-calls-with-gestures-free-ai.md) and [a transcriber and summarizer agent](/blog/posts/2026/08/transcriber-summarizer-agent.md), which can transcribe offline with Vosk.
- On OpenVidu Platform, the PRO edition adds the Sherpa speech engine, including NVIDIA's Nemotron 3.5 model, with a GPU image for heavier workloads.

## Conclusion

AI in video calls has split in two. The features everyone talks about (notes, translation, agents, avatars) mostly run in the vendor's cloud, behind meters. The features that make calls work at all (background effects, noise removal, packet-loss repair) already run on your device, because nothing else is fast enough. In 2026, open models have closed most of the gap in between. **Transcription, summaries, translated captions, voice agents and even questions about your past meetings can now run on hardware you control, mostly for free.** Licences, not technology, are where the remaining traps are.

So the question to ask your video platform isn't "do you have AI?" It's "**where does it run, and who can hear the audio?**"

If you're deciding how to bring AI into your own video calls, start by choosing the right layer: a ready-made meeting app with AI built in, or a platform to build your own agents on. **[Compare OpenVidu Meet and OpenVidu Platform](/openvidu-meet-vs-openvidu-platform.md)** to see which one fits.
