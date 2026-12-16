---
title: "End-to-end encryption in OpenVidu Meet"
description: "End-to-end encryption in OpenVidu Meet protects audio, video, chat and participant names so only the people in the meeting can read them, not the server."
keywords: end-to-end encryption, E2EE, encrypted video meetings, secure video conferencing, private video calls, OpenVidu Meet security, encrypted chat
---

# End-to-End Encryption

OpenVidu Meet supports **end-to-end encryption (E2EE)**: audio, video, chat messages and participant names are encrypted on each device and can only be decrypted by the other participants. The server only relays encrypted data; it never has access to the meeting content.

E2EE can be enabled or disabled on a per-room basis when [creating](../rooms/management.md#create-rooms) or [editing a room](../rooms/management.md#edit-rooms), from the **Features** section of the **Meeting** step of the configuration wizard. The same step also sets the room's [participant and duration limits](configuration.md), and toggles Live Captions, Chat and [Virtual Background](virtual-background.md).

![Room creation wizard with the end-to-end encryption option enabled](../../../assets/images/meet/meetings/e2e-encryption/room-wizard-e2ee-dark.webp#only-dark){ .round-corners loading=lazy }
![Room creation wizard with the end-to-end encryption option enabled](../../../assets/images/meet/meetings/e2e-encryption/room-wizard-e2ee-light.webp#only-light){ .round-corners loading=lazy }


!!! warning "E2EE Limitations"

    - **Recording is not available** for encrypted rooms: the server cannot decrypt the content, so it cannot produce a [recording](../recordings/overview.md). To record, disable E2EE for the room.
    - **Live broadcast is not available** for encrypted rooms either: the server cannot decrypt the meeting to stream it to a [live broadcast](live-broadcast.md) destination. Turning live broadcast on disables E2EE for the room.
    - **Live captions are not available** for encrypted rooms: the captions assistant cannot decrypt the audio, so it cannot produce [live captions](live-captions.md). Turning E2EE on turns live captions off for the room.
    - **Chat is not saved** in encrypted rooms: the server cannot read the messages, so it cannot keep them. Turning E2EE on turns [saving the room's chat](configuration.md#chat-saving) off, and the chat panel says that messages are not saved.
    - **The moderators chat** works in encrypted rooms and is not saved. The server cannot read encrypted messages, so it cannot tell the two chats apart: Meet sends the moderators chat only to moderators, and their browsers discard, without showing it, what a participant who may not write in it sends. See the [moderators chat](configuration.md#moderators-chat).
    - All participants must use **exactly the same passphrase** — there is no per-role or partial access.

## What is protected

When E2EE is active, everything participants share is encrypted on their device and unreadable to anyone outside the meeting:

<div class="grid cards" markdown>

-   :material-video:{ .lg .middle } __Video__

    ---

    Camera and screen-sharing video is encrypted before it leaves each device.

-   :material-microphone:{ .lg .middle } __Audio__

    ---

    Voice is encrypted, so conversations stay private.

-   :material-chat:{ .lg .middle } __Chat messages__

    ---

    In-meeting messages can only be read by participants with the passphrase.

-   :material-account:{ .lg .middle } __Participant names__

    ---

    Display names are encrypted too, revealing nothing about who is in the meeting.

</div>

## Joining an encrypted meeting

Every participant must enter the same **secret passphrase** to join. The encryption key is derived from it locally on each device, and a passphrase typed in the Join view never leaves the device. A passphrase given as the `e2ee-key` query parameter of a direct link or of an iframe `src` does reach the OpenVidu Meet server, with the request for the page, before the meeting removes it from the address bar.

When a member accesses an E2E-encrypted room, the [Join view](lifecycle.md#join-view) shows an **"end-to-end encrypted"** badge and a required passphrase field. With the correct passphrase, the meeting works like any other.

![Join view with the end-to-end encrypted badge and passphrase field](../../../assets/images/meet/meetings/e2e-encryption/join-e2ee-dark.webp#only-dark){ .control-height .round-corners loading=lazy }
![Join view with the end-to-end encrypted badge and passphrase field](../../../assets/images/meet/meetings/e2e-encryption/join-e2ee-light.webp#only-light){ .control-height .round-corners loading=lazy }

!!! warning "Share the passphrase through a trusted channel"

    OpenVidu Meet does not distribute the passphrase for you. Send it to room members through a separate, trusted channel. Anyone with the passphrase can decrypt the meeting content; anyone without it cannot.

## Joining with a wrong passphrase

If a participant's passphrase does not match the rest of the meeting, they are **locked out of all content**, while the meeting continues for everyone else. Because audio, video, chat and names share the same passphrase, the lockout is symmetric:

- **Others can't see or hear them.** Their video shows an encryption error and their name is masked as `******` in the video grid and the **"Participants"** panel.
- **They can't see, hear or read anyone else.** Every other participant appears as an encryption error with a masked name, and the chat stays empty — messages encrypted with a different key are never decrypted. A notice in the chat explains why.
- **The others are told in the chat.** When someone joins with a different passphrase, the chat of each participant shows a notice among the messages, with its time and without naming anyone: it says that someone joined with a different encryption key, that their messages will not arrive and that they will not see the participant's own. The notice raises no unread count or sound.

A wrong passphrase grants no partial access: the correct key sees everything, a wrong key sees nothing.

The screenshot below shows the meeting **from the perspective of a participant with a wrong passphrase**. The two correctly-keyed participants are chatting, but to this participant they appear only as encryption errors with masked names, and their messages never reach the chat.

![Meeting seen by a participant with a wrong passphrase: remote videos are unreadable](../../../assets/images/meet/meetings/e2e-encryption/wrong-key-meeting-dark.webp#only-dark){ .round-corners loading=lazy }
![Meeting seen by a participant with a wrong passphrase: remote videos are unreadable](../../../assets/images/meet/meetings/e2e-encryption/wrong-key-meeting-light.webp#only-light){ .round-corners loading=lazy }

A participant who joined with the wrong passphrase can leave and rejoin with the correct one to regain access.

