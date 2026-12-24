---
title: "OpenVidu Meet Web Component reference"
description: "Embed the OpenVidu Meet interface with the openvidu-meet Web Component, and drive it from your app with its attributes, commands and events."
---

# Web Component

OpenVidu Meet's Web Component allows embedding the refined, well-crafted OpenVidu Meet interface directly into your application. It offers **attributes** to customize the videoconferencing experience, exposes **commands** for programmatic control, and emits **events** for integration with your own application's logic.

## Installation

Include the following script in your HTML:

```html
<script src="https://{{ your-domain }}/meet/v1/openvidu-meet.js"></script>
```

## Usage

Add the `<openvidu-meet>` tag to your HTML. This will embed OpenVidu Meet interface into your application:

```html
<openvidu-meet room-url="{{ my-room-url }}"></openvidu-meet>
```

One of **`room-url`** or **`recording-url`** is required: the former determines the room to access, the latter the recording to display. Different instances of the web component using the same room URL will join the same meeting.

!!! info "A room URL is a room access link"
	The **room URL** is simply a [room access link](../../features/rooms/access.md): the URL an individual opens to access a room. The role and identity a participant gets depend on **which** access link you use. This guide and most examples use the **anonymous** moderator/speaker links for simplicity, but a room also has **user** and **identified-guest** links — see [Room Access](../../features/rooms/access.md) for the full picture.

	You can obtain a room's access links programmatically from your backend with the [REST API](rest-api.md): the `access.anonymous.moderator.url`, `access.anonymous.speaker.url` and `access.user.url` properties of the [MeetRoom :fontawesome-solid-external-link:{.external-link-icon}](api.html#/schemas/MeetRoom){:target="_blank"} object, or the unique `accessUrl` of an [identified-guest member](../../features/room-members/overview.md#users-vs-identified-guests).

## Preloading { #preloading }

The script above is small. The rest of the Web Component is downloaded the first time an `<openvidu-meet>` element is added to the page. If your page adds the element later, for example when the user clicks a "Join" button, preload that download so the meeting shows up sooner after the click:

```html
<link rel="modulepreload" href="https://{{ your-domain }}/meet/v1/openvidu-meet.esm.js" crossorigin>
```

Use the same address as in the script, changing only the file name. Add the link only to pages where the user is likely to join a meeting, since the browser downloads the whole Web Component even if no meeting is opened. If the page already contains the `<openvidu-meet>` element when it loads, you don't need it.

## Content Security Policy { #content-security-policy }

The Web Component runs in your page and opens its connections to OpenVidu Meet from it. If your page sets a [Content Security Policy :fontawesome-solid-external-link:{.external-link-icon}](https://developer.mozilla.org/en-US/docs/Web/HTTP/Guides/CSP){:target="_blank"}, allow the OpenVidu Meet origin in `connect-src` for HTTPS requests and for WebSocket too (`wss://`). The realtime connection of a participant [waiting to be admitted](../../features/meetings/locked-room.md) uses the WebSocket one.

```text
Content-Security-Policy: connect-src 'self' https://{{ your-domain }} wss://{{ your-domain }}
```

The chat's emoji picker also needs `style-src 'unsafe-inline'`, and it downloads its data from the OpenVidu Meet origin, which `connect-src` already allows. It does not work under `require-trusted-types-for 'script'`. The picker is the custom element `emoji-picker`: if your page defines an element with that name itself, the page and OpenVidu Meet share one definition.

```text
Content-Security-Policy: connect-src 'self' https://{{ your-domain }} wss://{{ your-domain }}; style-src 'self' 'unsafe-inline'
```

## API Reference

### Attributes

Declare attributes in the component to customize the meeting for your user.

<div class="nowrap-first-column" markdown>

--8<-- "meet/webcomponent/attributes.md"

</div>

Example:

```html
<openvidu-meet
	room-url="{{ my-room-url }}"
	participant-name="John Doe"
	participant-external-id="user-42"
	initial-video-active="false"
	language="es"
	leave-redirect-url="https://meeting.end.url/"
></openvidu-meet>
```

!!! info "Identify your own users"
	`participant-external-id` and `participant-metadata` are never interpreted by OpenVidu Meet: they travel untouched as the `externalId` and `metadata` properties of every participant payload, in the `participantJoined` / `participantLeft` events and webhooks and in the [Meetings REST API](rest-api.md), so your backend can correlate a participant with one of its own users.



### Commands

The OpenVidu Meet component exposes a set of commands that allow you to control the room from your application's logic.

<div class="nowrap-third-column" markdown>

--8<-- "meet/webcomponent/commands.md"

</div>

Invoke commands using JavaScript:

```javascript
const openviduMeet = document.querySelector('openvidu-meet');
openviduMeet.meetingLeave();
```

Commands that take parameters receive them as arguments, in the order listed in the table:

```javascript
openviduMeet.participantMute('participant-identity', { audioActive: false });
openviduMeet.mediaToggleVideo(false);
```

#### Mentions in a chat message { #chat-mentions }

`chatSendMessage` and `chatEditMessage` read the [mentions](../../features/meetings/chat.md#chat-mentions) from the text. Write `@` and the `participantIdentity` of a participant in the meeting, which the `participantJoined` event gives you, or `@meeting` for everyone:

```javascript
openviduMeet.chatSendMessage({ text: `@${participantIdentity} you have the floor` });
```

OpenVidu Meet writes each mention as `@` and the participant's name, so readers see `@Name`. An identity of nobody in the meeting, of someone who cannot read the chat or of the sender stays as text and mentions nobody. So does an `@` right after a letter, a digit or `_`, as in `info@meeting.com`.

An edit also keeps the earlier mentions whose `@name` is still in the new text, and never notifies.

### Events

The OpenVidu Meet component emits events that you can listen to in your application.

<div class="nowrap-first-column" markdown>

--8<-- "meet/webcomponent/events.md"

</div>


Listen to events using JavaScript event listeners:

```javascript
const openviduMeet = document.querySelector('openvidu-meet');

openviduMeet.addEventListener('meetingJoined', (event) => {
	console.log('The local participant has joined the meeting', event.detail);
});
```

You can also use the API `on` | `once` | `off`:

```javascript
const openviduMeet = document.querySelector('openvidu-meet');

openviduMeet.on('meetingJoined', (event) => {
	console.log('The local participant has joined the meeting', event);
});

openviduMeet.on('participantJoined', (event) => {
	console.log(`${event.participant.participantName} has joined the meeting`, event);
});

openviduMeet.once('meetingLeft', (event) => {
	console.log('The local participant has left the meeting', event.reason);
});
```

!!! info "Accessing the event payload"
	The way you access the event payload depends on the method you use to listen:

	- With the native **`addEventListener`** method, the callback receives a standard [`CustomEvent` :fontawesome-solid-external-link:{.external-link-icon}](https://developer.mozilla.org/en-US/docs/Web/API/CustomEvent){:target="_blank"}, so the payload is available in its **`detail`** property (e.g. `event.detail`).
	- With the **`on`** | **`once`** | **`off`** API, the callback receives the payload **directly** as its argument (e.g. `event`), without needing to access any `detail` property.

When the participant asks to close OpenVidu Meet, the component emits `embeddedCloseRequested`: that is the moment to remove it or show one of your own screens. Leaving the meeting does not emit it: `meetingLeft` fires and OpenVidu Meet shows its [End view](../../features/meetings/lifecycle.md#end-view), and `embeddedCloseRequested` follows when the participant closes that view. The meeting may still be running for everyone else.

```javascript
const openviduMeet = document.querySelector('openvidu-meet');

openviduMeet.once('embeddedCloseRequested', () => {
	openviduMeet.remove();
});
```

#### What a chat message carries { #chat-message }

The chat events, the result of `chatSendMessage` and the [chat webhooks](webhooks.md) share these fields:

- **`messageId`** names one message of the room. For a participant's message it is their `participantIdentity`, a colon and a UUID; for a system message, a UUID alone.
- **`channel`** is `all` for the chat with everyone and `moderators` for the [moderators chat](../../features/meetings/chat.md#moderators-chat).
- **`replyTo`** holds the `messageId` and the `participantIdentity` of the message it answers.
- **`mentions`** lists whom it mentions: `{ type: 'meeting' }` or `{ type: 'participant', participantIdentity, participantName }`. `chatMessageDeleted` does not carry it.
- **`sendDate`**, **`editDate`** and **`deleteDate`** are the times stamped by the browser that sent, edited or deleted the message. A system message carries the server's time.

`chatMessageReactionsChanged` carries the `messageId`, the `channel` and the reactions of the message, not the message itself.
