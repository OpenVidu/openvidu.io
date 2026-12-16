# AI in video calls on your own hardware: what actually runs in 2026

Every video call app now has AI. Zoom, Teams, Google Meet and Webex all caption what people say, write the meeting notes and translate. So in 2026 the useful question is no longer *whether* your calls use AI. It's **where that AI runs, who gets to hear the audio, and who pays per minute for it.** The surprise: a lot of it already runs on hardware you control, either locally on the participant's PC or on servers you own, and most of the rest can, with open models that are free for a company to use.

This post is the map we wish we'd had. We went through what the big vendors, the open-source projects and the developer platforms ship today. Then we sorted every AI feature by **where it can run**, collected the public performance numbers, and checked **whether the licences let a company run it for free**. That last check is where the surprises were.

## Table stakes vs the 2026 frontier

AI in video calls has split in two.

**The table stakes** are three features every major app now has:

- **Live captions.** Speech recognition turns what people say into text as they talk.
- **Meeting notes.** A large language model (LLM) reads the transcript and writes the summary, decisions and action items.
- **Translated captions.** Each participant reads the captions in their own language. Webex, for example, translates captions into more than 100 languages ([Webex Help Center](https://help.webex.com/nhjwwfb/) ).

Vendors no longer compete on having them, only on packaging: bundled in Zoom's paid plans, sold with Copilot licences at Microsoft, with Workspace editions at Google. And nearly all of it runs **in the vendor's cloud**.

**The frontier** is speech-to-speech translation that keeps your voice. You speak Spanish; your colleague in Berlin hears you in German, in a voice like yours. Google Meet made it generally available in February 2026 and in October expanded it to **63 languages in any combination** ([Google Workspace Updates](https://workspaceupdates.googleblog.com/2026/10/real-time-speech-translation-in-google-Meet-expands-to-63-languages-with-automatic-language-detection.html) ). Microsoft Teams has its Interpreter agent, with **20 hours per user per month** included in a Copilot licence ([Microsoft Learn](https://learn.microsoft.com/en-us/microsoftteams/interpreter-agent-teams) ). Zoom sells its own Voice Translator, and Cisco's Translator Agent was still in controlled availability in October.

Beyond voice, other uses of AI are arriving in calls too: photorealistic avatars that attend for you (Zoom, US customers first), and agents that act on what was decided once the meeting ends.

Look at the meters: 20 hours a month of interpretation at Microsoft, a 90-minute cap on Google Meet's base plans. Even the hyperscalers find cloud AI in calls too expensive to give away. That is the first reason to run it on your own hardware.

## The two places your own hardware runs AI in a video call

"Your own hardware" means two different things, and both keep the media away from third parties:

1. **The participant's PC or device.** This is local AI in the strict sense: the model runs on the same machine as the camera and microphone.
1. **Your servers.** Machines or cloud VMs that *you* provide and operate, next to your media server. The participant's device does nothing extra, and the audio still never reaches an AI vendor.

### 1. On the participant's PC: local AI

On the PC, AI can sit in three layers, from the web page down to the operating system.

#### In the page: JavaScript, WebAssembly and WebGPU

The app's own code can run models in the browser tab. Google Meet has done **background blur this way since 2020**, with a segmentation model of about 400 KB that labels every pixel as "person" or "background", in every frame ([Google Research](https://research.google/blog/background-features-in-google-meet-powered-by-web-ml/) ). Noise suppression fits here too: RNNoise, a small network that separates your voice from the dog and the keyboard, uses about 3% of one laptop CPU core and runs as WebAssembly.

Language models are now possible in the page as well. WebGPU frameworks such as WebLLM run small LLMs at roughly 70–80% of native speed on a laptop with a good GPU. The app ships the model; the browser only provides the compute.

#### In the browser engine

The browser itself is starting to ship AI that any page can call. Chrome desktop includes built-in models for translation and summaries, and on-device speech recognition. Put together, **translated captions computed entirely inside Chrome on the desktop** are feasible today, without the app shipping a model. The catch: only Chrome, only on desktop.

The codec is part of the engine too, and it has gone neural. When the network drops an audio packet, classic codecs repeat the last sound, which sounds robotic. Opus 1.5 instead *predicts* how your voice would have continued (Deep PLC), and its **DRED** feature sends a compact backup of recent speech in every packet. Each costs about 1% of a CPU core, although libopus ships them switched off and the browser or app has to turn them on ([Opus 1.5 demo](https://opus-codec.org/demo/opus-1.5/) ).

#### In the operating system and the NPU

Recent laptops have an NPU, a chip dedicated to AI. Windows Studio Effects uses it for background effects, eye contact, auto-framing and voice focus **below the application**, so every app inherits them, browser calls included. The richer effects need a Copilot+ PC with a 40+ TOPS NPU ([Microsoft Support](https://support.microsoft.com/en-us/windows/ai/ai-features/windows-studio-effects) ). Nice when you have one; but an app can't count on its users having that hardware.

Everything in these three layers happens before the media is encrypted, so it works with end-to-end encryption by design. And anything that touches every frame or every packet has to be fast, cheap and local. **Local AI in video calls isn't a niche idea: it's how the industry already does the hard real-time part.**

The numbers on the PC:

| Workload                | Open model                                                                                                | Layer       | Hardware                    | Reported speed                    |
| ----------------------- | --------------------------------------------------------------------------------------------------------- | ----------- | --------------------------- | --------------------------------- |
| Background blur         | [MediaPipe segmentation](https://ai.google.dev/edge/mediapipe/solutions/vision/image_segmenter) , ~400 KB | Page        | 2018 laptop, in the browser | 70 FPS for the full 720p pipeline |
| Noise suppression       | [RNNoise](https://github.com/xiph/rnnoise)                                                                | Page or app | Laptop CPU                  | ~3% of one core                   |
| Packet-loss concealment | [Opus 1.5 Deep PLC, DRED](https://opus-codec.org/demo/opus-1.5/)                                          | Codec       | Laptop CPU                  | ~1% of one core each              |
| Transcription           | [faster-whisper](https://github.com/SYSTRAN/faster-whisper) small                                         | App         | Desktop CPU (i7-12700K)     | 13 minutes of audio in 51 seconds |

Sources: [Google Research](https://research.google/blog/background-features-in-google-meet-powered-by-web-ml/) , [DeepFilterNet2 paper](https://arxiv.org/pdf/2205.05474) (RNNoise figure), [Opus](https://opus-codec.org/demo/opus-1.5/) , [faster-whisper](https://github.com/SYSTRAN/faster-whisper) . All figures are the publishers' own, measured on their hardware.

### 2. On your servers

This is where things changed most. The generative stack (transcription, summaries, voice agents) now runs at production speed on servers or VMs you rent or buy and operate yourself, next to your media server. It costs the participant's device nothing, and the audio never reaches a third party.

The numbers on a server:

| Workload                      | Open model                                                                                                 | Hardware                             | Reported speed                    |
| ----------------------------- | ---------------------------------------------------------------------------------------------------------- | ------------------------------------ | --------------------------------- |
| Transcription                 | [faster-whisper](https://github.com/SYSTRAN/faster-whisper) large-v2                                       | One consumer GPU (RTX 3070 Ti, 8 GB) | 13 minutes of audio in 16 seconds |
| Streaming captions            | [Kyutai STT](https://kyutai.org/stt/)                                                                      | One H100 GPU                         | 400 simultaneous streams          |
| Meeting summary               | [DeepSeek-R1-0528-Qwen3-8B](https://huggingface.co/deepseek-ai/DeepSeek-R1-0528-Qwen3-8B) , 4-bit (Q4_K_M) | Server CPU, no GPU                   | ~28 tokens per second             |
| Speech-to-speech conversation | [Kyutai Moshi](https://github.com/kyutai-labs/moshi)                                                       | GPU                                  | ~200 ms response                  |

Sources: [faster-whisper](https://github.com/SYSTRAN/faster-whisper) , [Kyutai](https://kyutai.org/stt) , [Leaseweb](https://blog.leaseweb.com/2026/04/05/amd-epyc-llm-inference-benchmark-cpu-vs-gpu/) , [Moshi paper](https://arxiv.org/html/2410.00037v2) . All figures are the publishers' own, measured on their hardware.

Read the summary row again: **a meeting summary doesn't even need a GPU.** At that speed a server CPU writes a 600-token recap in about 20 seconds. Reading a long transcript first adds time that nobody has benchmarked yet, which is fine for a recap that arrives after the call, but not for a live assistant.

## What you can run on your own hardware for free (and the licence traps)

"Open model" doesn't always mean "free for your company". The restriction usually sits in the **weights**, not the code. Here is what we found, judging each option for commercial use on your own PCs and servers:

| Feature                      | Free option you can run yourself                                                                                                                                                                                           | Where it runs                          | Verdict                        |
| ---------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | -------------------------------------- | ------------------------------ |
| Background blur              | [MediaPipe](https://github.com/google-ai-edge/mediapipe) (Apache 2.0)                                                                                                                                                      | PC (browser)                           | ✅ Free                        |
| Noise suppression            | [RNNoise](https://github.com/xiph/rnnoise) , [DeepFilterNet](https://github.com/Rikorose/DeepFilterNet) , [DTLN](https://github.com/breizhn/DTLN)                                                                          | PC (browser or app) or server          | ✅ Free                        |
| Packet-loss concealment      | [libopus 1.5](https://opus-codec.org/release/stable/2024/03/04/libopus-1_5.html) (BSD)                                                                                                                                     | PC or server                           | ✅ Free                        |
| Live captions                | [Vosk](https://alphacephei.com/vosk/) (most models Apache 2.0; a few are non-commercial, so check yours), [Whisper](https://github.com/openai/whisper) / [faster-whisper](https://github.com/SYSTRAN/faster-whisper) (MIT) | Server (CPU or GPU), or a capable PC   | ✅ Free                        |
| Meeting summaries            | [Qwen3](https://github.com/QwenLM/Qwen3) , [gpt-oss](https://github.com/openai/gpt-oss) (Apache 2.0) via [llama.cpp](https://github.com/ggml-org/llama.cpp) or [Ollama](https://ollama.com/)                               | Server (CPU after the call, or GPU)    | ✅ Free                        |
| Translated captions          | [MADLAD-400](https://github.com/google-research/google-research/tree/master/madlad_400) (Apache 2.0), [Opus-MT](https://github.com/Helsinki-NLP/Opus-MT) (Apache 2.0 or CC-BY, per language pair)                          | Server CPU or PC (browser)             | ✅ Free                        |
| Voice agents in the call     | [LiveKit Agents](https://github.com/livekit/agents) or [Pipecat](https://github.com/pipecat-ai/pipecat) , with local STT, LLM and TTS ([Kokoro](https://huggingface.co/hexgrad/Kokoro-82M) )                               | Server (CPU orchestration, GPU models) | ✅ Free                        |
| Voice-preserving translation | [Kyutai Hibiki](https://github.com/kyutai-labs/hibiki) (CC-BY), **French→English only**                                                                                                                                    | Server GPU                             | ⚠️ Free with conditions        |
| Photoreal AI avatars         | [MuseTalk 1.5](https://github.com/TMElyralab/MuseTalk)                                                                                                                                                                     | Server GPU (12–24 GB)                  | ⚠️ Free after a licence review |
| Eye contact, relighting      | [NVIDIA Maxine](https://docs.nvidia.com/maxine/)                                                                                                                                                                           | GPU                                    | 💰 Paid in production          |
| Sign-language translation    | none downloadable yet                                                                                                                                                                                                      | —                                      | ❌ No option to run yourself   |

**The traps** we'd warn any product team about:

- **Non-commercial weights behind "open" models.** NLLB-200, the most popular "free translation model", is CC-BY-NC. So are Meta's Seamless translation models, Kyutai's multilingual Hibiki-Zero and F5-TTS voice cloning; XTTS-v2 ships under a non-commercial licence nobody can buy out any more, and Wav2Lip lip-sync forbids commercial use.
- **"Apache, with extra clauses."** Agora's TEN agent framework adds conditions that forbid deployments competing with Agora ([LICENSE](https://github.com/TEN-framework/ten-framework/blob/main/LICENSE) ).
- **Telemetry on by default.** pyannote (speaker diarization) and vLLM send usage data unless you switch it off. A "nothing leaves our servers" promise needs both turned off.
- **Regional exclusions.** Llama 3.2 Vision withholds its licence from companies based in the EU.

The honest summary: **everything per-frame and most per-meeting features are free to run on your own hardware today. Voice-cloned translation and avatars are possible, with conditions.**

## Why where the AI runs matters

- **Privacy you don't have to take on trust.** Since Zoom's 2023 terms-of-service backlash, every vendor promises not to train on your calls. A promise is fine; not needing one is better. If the audio never reaches the vendor, there is nothing to promise.
- **End-to-end encryption.** Server-side AI can't hear encrypted media. Teams lists Microsoft 365 Copilot among the features unavailable in end-to-end encrypted meetings ([Microsoft Learn](https://learn.microsoft.com/en-us/microsoftteams/teams-end-to-end-encryption) ), and Zoom disables its AI features and live transcription when end-to-end encryption is on ([Zoom Support](https://support.zoom.com/hc/en/article?id=zm_kb&sysparm_article=KB0065408) ). AI on the participant's PC works with E2EE; AI on your own servers removes the third party instead.
- **Regulation.** The EU AI Act has banned emotion recognition in workplaces and classrooms since February 2025. In the US, wiretap and biometric lawsuits target notetaker vendors that can access call audio, such as the class action against Otter.ai ([NPR](https://www.npr.org/2025/08/15/g-s1-83087/otter-ai-transcription-class-action-lawsuit) ). Keeping the processing in-house simplifies the data-flow story. This is not legal advice, but the trend is clear.
- **Cost.** Cloud AI in calls is metered everywhere. On the participant's PC, AI costs nothing per minute; on your own servers it's a fixed cost instead of a meter.

## The honest trade-offs

AI on your own hardware is not free to run even when its licence is. It moves the cost, and it has limits:

- **The participant's hardware.** AI on the PC spends someone's CPU, GPU or battery. In-browser LLMs need a capable GPU, and NPU effects need a laptop tier most participants don't have.
- **Browser fragmentation.** Chrome's built-in AI and the WebNN standard (the web's route to NPUs) aren't available in Firefox, Safari or on mobile yet, so browser features need a server fallback.
- **Quality varies.** Lightweight engines like Vosk run anywhere on a CPU, but Whisper-class models are generally more accurate when you have a GPU. Nobody has published a recent quality benchmark of small open models writing meeting summaries.
- **Top-end features.** The best multilingual, voice-preserving translation is still a cloud service. The only commercially usable open end-to-end model covers French to English only. A chain of open parts is possible, but nobody has published its end-to-end delay.
- **Servers are a real cost.** Self-hosting turns a per-minute bill into GPUs and operations. We found no sourced cloud-versus-self-hosted cost comparison, so we won't invent one: the meters above show the cloud cost is real, and the throughput figures suggest owned hardware amortizes well at scale.

## Bolder ideas you could run on your own hardware

Captions and summaries are the safe bets. Researchers are also building stranger things that run without any vendor cloud. None of them is a product you can switch on today, but all have published code or numbers:

- **Captions that read lips when the room is loud.** Auto-AVSR, from Imperial College London and Meta AI, recognises speech from the audio and the speaker's lips together. In quiet rooms the video adds almost nothing, but in heavy noise it changes everything: with white noise louder than the voice, the word error rate falls from 88.9% with audio alone to 24.2% with audio plus lips ([Auto-AVSR paper](https://arxiv.org/abs/2303.14307) ). A video call already carries both signals to your server. The code is Apache 2.0; the licence of the trained models is not stated, so check before you ship.
- **Pulse from the webcam.** Remote photoplethysmography reads the heart rate from tiny colour changes in a face on video. The open rPPG-Toolbox bundles 7 classic and 10 neural methods with pretrained models ([rPPG-Toolbox](https://github.com/ubicomplab/rPPG-Toolbox) ). Think of telehealth check-ins where the video never leaves the clinic's servers. Two caveats: it's a research toolbox that works on recorded video, not a medical device, and its licence forbids, among other things, diagnosing a medical condition without human oversight.
- **A codec that redraws your face.** Gemino, from MIT and Microsoft Research, sends a tiny low-resolution stream and rebuilds full-resolution video from one high-quality reference image of the speaker: **2.2–5× less bitrate than traditional codecs for the same perceived quality**, upsampling 128×128 frames at 15 kbps to 1024×1024 in 27 ms on a GPU ([NSDI 2024 paper](https://www.usenix.org/conference/nsdi24/presentation/sivaraman) ). It's a research prototype that needs a GPU at each end, built on a Python WebRTC stack, but it points at calls that hold up on very poor links.
- **Upscaling the other person's video on your own GPU.** NVIDIA's RTX Video Super Resolution upscales video playing in Chrome or Edge on an RTX 30 or 40 series card, up to 4K, and cleans up compression artefacts ([NVIDIA](https://blogs.nvidia.com/blog/rtx-video-super-resolution/) ). It's a free, proprietary driver feature, and NVIDIA doesn't mention video calls, so test it on yours before counting on it.

## Where OpenVidu fits

OpenVidu is self-hosted: it runs on servers or VMs you provide, so the second place, your own servers, is built in. Two questions decide what you get: which product you use, and which edition you run it on.

### What each product does

**[OpenVidu Meet](https://openvidu.io/3.10/meet/index.md)**, the ready-made meeting app:

- **[Live captions](https://openvidu.io/3.10/meet/features/meetings/live-captions/index.md)** from a speech-to-text agent running on your own nodes, so the audio isn't sent to a speech-to-text vendor. Captions are on by default for new rooms and use English unless you configure another language model for the deployment.
- **Two limits to know.** Live captions and [end-to-end encryption](https://openvidu.io/3.10/meet/features/meetings/e2e-encryption/index.md) can't be enabled in the same room, because the captions service can't decrypt the audio. And captions aren't available in local Meet deployments.
- **[Virtual backgrounds](https://openvidu.io/3.10/meet/features/meetings/virtual-background/index.md)**, blur or image, processed on each participant's PC, in the browser.

**[OpenVidu Platform](https://openvidu.io/3.10/docs/index.md)**, for developers building their own app, gives you the pieces:

- **[Live captions](https://openvidu.io/3.10/docs/ai/live-captions/index.md)** from the same Speech Processing agent, a Docker container on your nodes, which your app receives and displays.
- **[Custom agents](https://openvidu.io/3.10/docs/ai/custom-agents/index.md)** built with the open LiveKit Agents framework, in Python or Node, where you plug in the open models from this post. Our team showed two examples: [controlling a call with hand gestures using MediaPipe in the browser](https://openvidu.io/3.10/blog/2026/08/11/control-video-calls-with-gestures-free-ai/index.md), with no video sent to the cloud, and [a transcriber and summarizer agent](https://openvidu.io/3.10/blog/2026/08/04/transcriber-summarizer-agent/index.md) that transcribes offline with Vosk. Its summaries use OpenAI or AWS today; swapping in a local LLM is the kind of change custom agents are for.

### Which edition has what

Both products run on either edition, and the edition decides which speech-to-text engine the captions agent can use, in Meet and in Platform alike:

- **OpenVidu COMMUNITY (free).** Captions transcribe with **Vosk** on CPU: about 40 audio tracks at once on 8 vCPUs with its small models, in about a dozen languages, without punctuation. Virtual backgrounds and custom agents don't depend on the edition.
- **OpenVidu PRO.** Adds the **Sherpa** engine to the same captions agent. On CPU it brings more accurate models with punctuation for English, Spanish, German and French. On nodes with an NVIDIA GPU it runs NVIDIA's Nemotron 3.5 model: 40 languages with automatic detection, about 15 tracks per NVIDIA T4.

## Conclusion

AI in video calls has split in two. The features everyone talks about (notes, voice translation, agents, avatars) mostly run in the vendor's cloud, behind meters. The features that make calls work at all (background effects, noise removal, packet-loss repair) already run locally on the participant's PC, because nothing else is fast enough. In 2026 open models have closed most of the gap in between: **transcription, summaries, translated captions and voice agents can run on hardware you control, mostly for free.** Licences, not technology, are where the remaining traps are.

So the question to ask your video platform isn't "do you have AI?" It's "**where does it run, and who can hear the audio?**"

If you want that answer to be "on our own servers", start by choosing the right layer: a ready-made meeting app with captions built in, or a platform to build your own agents on. **[Compare OpenVidu Meet and OpenVidu Platform](https://openvidu.io/3.10/openvidu-meet-vs-openvidu-platform/index.md)** to see which one fits.
