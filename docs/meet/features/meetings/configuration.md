---
title: "Meeting configuration in OpenVidu Meet"
description: "Cap how many participants a meeting admits and how long it lasts, and choose whether participants join with the microphone and camera on."
---

# Meeting configuration

A few settings of a [room](../rooms/overview.md) shape every meeting held in it. They are configured in the **Configuration** section of the **Meeting** step of the room wizard when [creating](../rooms/management.md#create-rooms) or [editing](../rooms/management.md#edit-rooms) the room, or through the `config` object of the room via the [REST API](../rooms/management.md#rest-api-reference):

- A [participant limit](#participant-limit).
- A [duration limit](#duration-limit).
- The [initial state of the microphone and the camera](#initial-device-state) of every participant.
- Whether the room [saves its chat](#chat-saving).
- [Reactions to chat messages](#chat-reactions).
- [Editing chat messages](#chat-editing).
- [Deleting chat messages](#chat-deleting).
- [Replying to chat messages](#chat-replies).
- [Mentioning people in the chat](#chat-mentions).
- [Emoji in the chat](#chat-emoji).
- The [moderators chat](#moderators-chat).

![Meeting step of the room configuration wizard](../../../assets/images/meet/meetings/configuration/room-wizard-meeting-dark.png#only-dark){ .round-corners loading=lazy }
![Meeting step of the room configuration wizard](../../../assets/images/meet/meetings/configuration/room-wizard-meeting-light.png#only-light){ .round-corners loading=lazy }

!!! info
    The **Features** section of the same step toggles the in-meeting features that have their own page: [End-to-End Encryption](e2e-encryption.md), [Live Captions](live-captions.md), chat and [Virtual Backgrounds](virtual-background.md). The chat feature has its own saving setting, described [below](#chat-saving).

    The **Room Access** step holds one more setting that shapes who enters every meeting: the [locked room](locked-room.md), the `lock` property of the room access settings, which makes participants ask to join and wait until a moderator admits them.

## Participant limit { #participant-limit }

The **participant limit** caps how many participants may be in the meeting at the same time, from 1 to 30. Once it is reached, anyone else trying to join is told the meeting is full. Leave it empty for no limit.

Via the REST API it is the `config.maxParticipants` property of the room configuration; `null` lifts the limit. The meeting settings cannot be changed while a meeting is in progress; a change applies from the next meeting.

## Duration limit { #duration-limit }

The **duration limit** ends the meeting automatically after the given number of minutes, from 1 to 1440 (one day), exactly as if a moderator had ended it for everyone. Leave it empty for unlimited meetings.

During the last five minutes, participants see the time remaining in the status rail of the [Meeting view](lifecycle.md#meeting-view) and are warned that the meeting is about to end. When the meeting ends, the [End view](lifecycle.md#end-view) tells them the meeting reached its maximum duration.

![Meeting view counting down the last minutes of a duration-limited meeting](../../../assets/images/meet/meetings/configuration/meeting-ending-soon-dark.png#only-dark){ .round-corners loading=lazy }
![Meeting view counting down the last minutes of a duration-limited meeting](../../../assets/images/meet/meetings/configuration/meeting-ending-soon-light.png#only-light){ .round-corners loading=lazy }

Via the REST API it is the `config.maxDurationMinutes` property of the room configuration; `null` lifts the limit. The end time is fixed when the meeting starts and can be read with the [Meetings REST API :fontawesome-solid-external-link:{.external-link-icon}](../../embedded/reference/api.html#/operations/meetingGet){:target="_blank"}. An integration can tell the two kinds of end apart: the [`meetingEnded` webhook :fontawesome-solid-external-link:{.external-link-icon}](../../embedded/reference/api.html#/webhooks/meetingEndedWebhook){:target="_blank"} carries `reason: max_duration_reached`, and the `meetingLeft` [event](../../embedded/reference/webcomponent.md#events) of an embedded meeting carries `reason: meeting_ended_by_duration_limit`.

## Initial device state { #initial-device-state }

**Microphone on when joining** and **Camera on when joining** decide whether participants join the meeting with the device active. Both are on by default.

This is an initial state, not a restriction: a participant can turn the device on or off at any time during the meeting. To prevent a participant from publishing audio or video, deny the `mediaPublishAudio` or `mediaPublishVideo` [permission](../rooms/access.md#predefined-roles) instead; a denied permission always wins over the initial state.

Via the REST API these are the `config.initialAudioActive` and `config.initialVideoActive` properties of the room configuration. When OpenVidu Meet is [embedded](../../embedded/intro.md), the `initial-audio-active` and `initial-video-active` [attributes](../../embedded/reference/webcomponent.md#attributes) of the Web Component take precedence over the room's setting whenever they are set.

## Chat saving { #chat-saving }

With **Save the room's chat** on, the server keeps the chat messages of the room's meetings. The setting is available while chat is on: with chat off it is shown disabled and keeps its value.

Below it, the question **People who join the meeting see** sets what a participant who joins, reloads the page, reconnects or is granted permission to read the chat finds in the chat panel. It is disabled while saving is off and keeps its value:

| Answer                                  | What a participant sees                                                                                                                                  |
| --------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **No messages from before they joined** | Only what is written while they are in the meeting. Reloading clears it. The messages are still saved.                                                   |
| **Messages from the current meeting**   | The messages of the meeting in progress. This is the default.                                                                                            |
| **Messages from all meetings**          | The messages of the meeting in progress and, scrolling up, those of the room's earlier meetings, each meeting under a divider with the day it started.   |

The last 20 messages are shown first and earlier ones load as the participant scrolls up. The setting applies from the next meeting of the room: a meeting keeps the configuration it started with.

Rooms created from the application or through the REST API save their chat by default; rooms that existed before OpenVidu Meet 3.11.0 keep not saving it. In a room that does not save its chat, messages exist only among the participants of the meeting, and the chat panel says that they are removed when the meeting ends.

Messages of anonymous participants are saved too and, in every room, other participants see them labelled **Anonymous** next to the name. The messages stay on the server until the [room is deleted](../rooms/management.md#delete-rooms), even when saving is later turned off, and removing a member from the room does not remove their messages: they stay in the history, with the name the member had and the label **Former member**. Rooms with [end-to-end encryption](e2e-encryption.md) never save their chat.

While the option is off, the wizard notes that people who join later do not see earlier messages and people who reconnect miss what changed while they were away.

Via the REST API they are the `config.chat.persist` and `config.chat.history` properties of the room configuration (`none`, `current_meeting` and `all_meetings`).

## Chat reactions { #chat-reactions }

Participants with permission to read and write the chat react to any message of a participant with one of the eight [reactions of the meeting](reactions.md): an action bar appears over the message when the pointer is over it, or on a long press on a touch screen, and a button opens the message menu, which also copies its text. Each reaction shows how many participants used it, and hovering over it shows their names. A participant reacts with each kind once: using their own reaction removes it, and using someone else's adds their own. Reacting raises no notification and does not change the unread count. System messages cannot be reacted to.

Reactions to messages do not depend on the meeting's reactions setting or on the permission to send meeting reactions: they only need the chat permissions.

In a room that saves its chat, reactions are saved with the message and shown to participants who join, reload or reconnect, with the names the participants had when they reacted. In a room that does not save its chat, reactions exist only among the participants of the meeting, so someone who reconnects or joins later does not see them. An anonymous participant gets a new identity every time they join, so after joining again they cannot remove the reactions of their earlier visit.

## Editing chat messages { #chat-editing }

Participants with permission to write the chat edit their own messages at any moment, from the message menu (**Edit**) or by pressing the up arrow in the empty message input, which edits their last message and, pressed again, the one before. The message opens in the input; saving replaces the text and **Esc** or the close button cancel. A draft already in the input is set aside and comes back afterwards. The text cannot be empty and keeps the 500-character limit; saving it unchanged closes the edit without marking the message.

An edited message keeps its place, time and reactions and shows **edited**, with the time of the edit on hover. Other participants see only the result: editing raises no notification or sound and does not change the unread count. The earlier text is not kept. System messages cannot be edited.

A member or user keeps their identity and edits their messages of any meeting. An anonymous participant gets a new identity every time they join, so they edit only the messages they sent since they joined.

In a room that saves its chat, the edit is stored on the same message and shown to participants who join, reload or reconnect. In a room that does not save its chat, edits exist only among the participants of the meeting: someone who reconnects keeps the earlier text of the message, and someone who joins later sees nothing earlier.

## Deleting chat messages { #chat-deleting }

Participants with permission to write the chat delete their own messages, of any meeting the chat shows, from the message menu (**Delete**). Participants who also have the `chatAdmin` permission, which the moderator role has by default, delete the messages of other participants too, including those of earlier meetings and of people who left. `chatAdmin` only takes effect together with the permissions to read and write the chat. System messages cannot be deleted. Deleting asks for confirmation ("Delete this message? This cannot be undone.") and cannot be undone.

A deleted message is not removed: it stays in its place as a line that reads **This message was deleted** when its author deleted it and **A moderator deleted this message** otherwise, without naming who. The line keeps the author and the time, but the text, the reactions and the actions of the message are gone. Deleting a message that nobody has read yet closes its notice and lowers the unread count.

In a room that saves its chat, the deletion is stored on the same message and shown to participants who join, reload or reconnect. In a room that does not save its chat, deletions exist only among the participants of the meeting: someone who reconnects still sees the text of the deleted message, and someone who joins later sees nothing earlier.

## Replying to chat messages { #chat-replies }

Participants with permission to write the chat reply to any message of a participant, their own included, from **Reply** in the action bar or the message menu. A bar above the message input reads **Replying to** and the sender's name, with the start of the message, and the close button or **Esc** cancel the reply. Sending a message, or choosing **Reply** on another message, replaces it. A double click on a message only selects its text. System messages and deleted messages cannot be replied to, and a participant without permission to write the chat can only copy messages.

A reply shows a quote of the original above its text, with the sender's name and the first line of the message. The quote follows the original: an edited message shows its current text, and a deleted one shows **Deleted message**. Using the quote scrolls to the original and highlights it for a moment, loading earlier messages first if it is in history not loaded yet. When the participant does not have the original, for example because it was sent before they joined a room that does not save its chat, the quote reads **Message not available**. Until the original is shown, the quote reads **Earlier message** after the sender's name when it is known.

A reply is a message like any other: it raises the same notification and counts as unread, and it does not call the original sender's attention in any other way. Replies work in every chat, also in rooms that do not save it. In a room that saves its chat, the reply is stored with the identity of the original and shown to participants who join, reload or reconnect; the quote stores no copy of the original's text, so deleting the original changes the quote of every reply to it, and deleting a reply removes its quote.

## Mentioning people in the chat { #chat-mentions }

Participants with permission to read and write the chat type `@` in the message input to mention someone. A list opens with **@meeting** first and then the participants in the meeting who can read the chat, except the one typing; it narrows as they keep typing, tells two equal names apart by role or by the time they joined, and drops anyone who leaves the meeting. The arrow keys choose, **Enter** or a click inserts `@` and the name, and **Esc** closes the list. **@meeting** mentions everyone in the meeting, and any participant who can write the chat can use it: it needs no extra permission.

A message mentions each participant inserted from the list whose `@name` is still in its text, and the whole meeting when it holds `@meeting`. Typing a name without choosing it from the list mentions nobody, and deleting the `@name` from the text removes the mention. An `@` right after a letter, a digit or `_` does not start a mention. `meeting` is reserved: no participant can join a room without end-to-end encryption under that name, and one who asks to gets a suffix, as with any name already taken.

The message shows highlighted to the participants it mentions, and every participant sees the `@name` of each mention highlighted in its text, also in the history. A deleted message shows as deleted, without highlight.

With the chat panel closed, a message that mentions the participant raises a notice that reads "*name* mentioned you" with the text of the message, instead of the new-message notice, and plays the sound. The notice has a field to reply without opening the chat, shown only to participants who can write it: sending from it answers that message and closes the notice. Using the notice opens the chat on the message. The chat button shows a mention mark next to the unread count until the participant opens the chat, replies from the notice or has no unread mention left; the count itself does not change. The notice stays until it is used or closed, its message is deleted, the chat is opened or a newer mention replaces it; while it is on screen, other messages, system messages included, only add to the unread count. With the panel open, a mention raises no notice and arrives highlighted, and while the participant reads earlier messages the new-messages button reads "You were mentioned" with the number of new messages.

[Editing](#chat-editing) a message replaces its mentions, but an edit never notifies anyone, and deleting a message drops them. In a room that saves its chat the mentions are saved with the message and shown to participants who join, reload or reconnect, with the name the mentioned participant had; in a room that does not, they exist only among the participants of the meeting.

## Emoji in the chat { #chat-emoji }

Participants with permission to write the chat add emoji to a message with the emoji button of the message input. The picker offers every Unicode emoji by category, with a search field and a choice of skin tone, in the language of the meeting and with the colours of the meeting's theme. Its first row holds the favourites, the emoji the participant uses most, which the browser keeps for each language. The picker stays open to choose several emoji, each placed where the cursor is, and closes with **Esc**, with a click outside it or when the message is sent. It works when writing, replying and editing, and in every chat, also in rooms that do not save it.

The emoji is part of the text: it is sent, quoted and edited like any other character. A message of one to three emoji and nothing else shows them at double size; next to text they take the size of the letters. The limit of 500 characters counts text units, the same in the browser and the server: 👍 takes 2 and a family 👨‍👩‍👧 takes 8. The input shows a counter from 450 characters, and the picker inserts no emoji that does not fit whole, turning the counter red instead.

The emoji data is served by the OpenVidu Meet server itself, never by a third party, and is downloaded only the first time a browser opens the picker in each language; later openings reuse it. On phones and other narrow touch screens, those with a shorter side under 600 px, the button is not shown, as the keyboard of the device already has emoji. When the Web Component or the server sits behind a Content Security Policy, see [its requirements](../../embedded/reference/webcomponent.md#content-security-policy).

## Moderators chat { #moderators-chat }

Every room with chat has a second chat that only moderators read and write: a place to agree on admitting someone, cutting a question or giving the floor without the whole meeting reading it. It has no setting of its own: it exists while the room's chat is on, and its messages are saved or not as the room's [chat saving](#chat-saving) says, with the same history choice.

A participant whose role is `moderator` reads it with the `chatRead` permission and writes in it with `chatWrite`; there is no permission for it. A member whose [moderator role](../rooms/access.md#moderator) lacks any permission of the room's moderator role counts as a speaker and has no moderators chat. Reactions, edits, replies and mentions work as in the chat with everyone and stay in their chat: `@` offers only moderators and `@meeting` notifies only them.

A moderator opens the chat panel on a list of the two chats, each with its last message and unread count; the moderators chat is labelled **Moderators only** and the chat button adds up both. Everyone else goes straight to the chat with everyone. A participant promoted to moderator gets the moderators chat without rejoining, and one who loses the role goes back to the chat with everyone and keeps nothing of the other. In an [encrypted room](e2e-encryption.md) the chat is not saved.

## Chat and your application { #chat-integration }

OpenVidu Meet lets your application send messages to a meeting's chat and learn about the messages written in it.

**System messages (REST API).** The [`chatSendMessage` :fontawesome-solid-external-link:{.external-link-icon}](../../embedded/reference/api.html#/operations/chatSendMessage){:target="_blank"} operation sends a text of up to 500 characters to the chat of a room's running meeting. It only accepts the [API key](../../embedded/reference/rest-api.md#generate-an-api-key). The message is a system message: participants with permission to read the chat receive it live, and the chat panel shows it as a centred notice, without a sender name. While the panel is closed, a **Notice** notification previews its text and opens the chat. The room needs chat enabled and a meeting running. In a room that saves its chat, system messages are saved like any other message; in one that does not, only the participants in the meeting receive them. Each call sends a new message, so repeating a call, for example to retry after a timeout, shows the message twice. With `channel` `moderators` it goes to the [moderators chat](#moderators-chat) instead, also when no moderator is in the meeting.

**Webhook.** The `chatMessageReceived` [webhook](../../embedded/reference/webhooks.md) is sent at most once for every saved message, participants' and system ones. Rooms that do not save their chat and rooms with [end-to-end encryption](e2e-encryption.md) send no webhook, so it is not a way to observe every message of a meeting.

The `chatMessageReactionsChanged` webhook is sent for every stored change of the reactions of a message, and the `chatMessageUpdated` webhook for every stored edit of a message and the `chatMessageDeleted` webhook for every stored deletion, under the same conditions.

**Embedded events and commands.** When OpenVidu Meet is [embedded](../../embedded/intro.md), the `chatMessageReceived` [event](../../embedded/reference/webcomponent.md#events) tells the host application about every new message of the meeting, in any room with chat and also in encrypted ones: other participants' messages as they arrive, the local participant's own when sent, and system messages. It is sent to participants with permission to read the chat, never for the history loaded when joining. The `chatSendMessage` [command](../../embedded/reference/webcomponent.md#commands) sends a message as the local participant, as if they typed it, and requires the `chatWrite` and `chatRead` permissions. Its method resolves with the message it sent as `data`, in the shape of the `chatMessageReceived` event, so the host knows the `messageId` without waiting for the event. The `chatReactToMessage` command adds or removes the local participant's reaction on a message of the chat, given its `messageId`, and requires the same permissions. The `chatMessageReactionsChanged` event reports every change of the reactions of a message, with its `channel` and the whole state of its reactions. The `chatEditMessage` command replaces the text of the local participant's own message, given its `messageId` and the new `text`, and requires the `chatWrite` permission; the `chatMessageUpdated` event reports every edit with the edited message, in any room with chat. The `chatDeleteMessage` command deletes a message of the chat, given its `messageId`, and requires the `chatWrite` permission, plus `chatAdmin` for the message of another participant; the `chatMessageDeleted` event reports every deletion with the emptied message and `deletedBy`, in any room with chat. Messages of the `chatMessageReceived` and `chatMessageUpdated` events, the history and the webhooks carry `replyTo`, with the `messageId` and `participantIdentity` of the message they answer, and the `chatSendMessage` command accepts `replyTo` with the `messageId` of the message to answer. A `messageId` names one message of the room: for a participant's message it is their `participantIdentity`, a colon and a UUID, and for a system message a UUID alone. The command fails when the chat does not show that message, and when the message is a system or a deleted one. The REST `chatSendMessage` operation sends no replies.

Messages of the `chatMessageReceived` and `chatMessageUpdated` events, the history and the webhooks also carry `mentions`: a list of `{ type: 'meeting' }` or `{ type: 'participant', participantIdentity, participantName }` that says who the message mentions. The `chatSendMessage` and `chatEditMessage` commands take no `mentions`: the text names who it mentions with `@` and the `participantIdentity` of a participant in the meeting who can read the chat, which the host learns from `participantJoined`, or `@meeting` for the whole meeting. The identity ends at the first character an identity cannot hold, and Meet writes each mention as `@` and the participant's name, so readers get `@Name` and the message's `mentions`. An identity of nobody in the meeting, of someone without permission to read the chat or of the sender stays as text and mentions nobody, and so does an `@` right after a letter, a digit or `_`, as in `info@meeting.com`. The 500 characters of the text count once the mentions are written as names, and a text that mentions more than 50 participants fails with `invalid_parameters`. An edit reads its new text: it mentions the identities it names and keeps the earlier mentions whose `@name` the text still holds. An edit never notifies. The `chatMessageDeleted` event and webhook carry no `mentions`. The REST `chatSendMessage` operation sends no mentions.

**Channel.** Every chat message, event and webhook carries `channel`: `all` for the chat with everyone and `moderators` for the [moderators chat](#moderators-chat). The `chatSendMessage` command takes `channel` too, `all` by default, and fails with `permission_denied` for `moderators` when the participant is not a moderator. Events reach only the hosts of participants who read that chat, and webhooks carry both chats, so an application that shows the chat to everyone has to filter by `channel` first.

A message has one date: `sendDate` is the time the sender's browser stamped when it sent the message, and `editDate` and `deleteDate` the time the editing or deleting browser stamped. When the sender's clock is right, every browser, the `chatMessageReceived`, `chatMessageUpdated` and `chatMessageDeleted` webhooks, the embedded events and the history show that same value, and a message delivered again to someone who joins keeps it. Otherwise each one bounds it on its own: the server keeps each date between the start of the meeting (the date of the message itself, for an edit or a deletion) and its own time, and a browser does the same with its estimate of the server's time, leaving a date up to 5 seconds past it unchanged, so a sender's clock that is ahead or behind does not move a message outside the meeting; a system message carries the server's time. The history lists saved messages in the order the server stored them, which their dates can differ from.

**Result of the chat commands.** Every method of the `<openvidu-meet>` element returns a promise that always resolves, with `{ success: true }` or `{ success: false, error: { code, message } }`; code that ignores it keeps working, and the console warning of a rejected command stays. The promise resolves when the action is done in the browser, not when a message is stored. The chat commands fail with:

| Code                 | When                                                                                                                                                                              |
| -------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `not_available`      | The room has the chat disabled, or Meet has not started or is not in a phase that allows the command.                                                                             |
| `permission_denied`  | The participant lacks `chatRead` or `chatWrite`, writes to `moderators` without being a moderator, edits another participant's message, or deletes one without `chatAdmin`.                                                         |
| `not_found`          | The chat does not show the `messageId`.                                                                                                                                           |
| `invalid_parameters` | The target is a system or a deleted message, the text is blank or over 500 characters, the text mentions more than 50 participants, the value is not a reaction, the `channel` does not exist, or the message answers one of the other chat.                     |
| `failed`             | The action or the server failed.                                                                                                                                                  |

A command that changes nothing, such as the same reaction twice or deleting a deleted message, resolves `{ success: true }`. See the [commands reference](../../embedded/reference/webcomponent.md#commands) for the codes of every command.

**Iframe.** A host that embeds Meet in an iframe posts the commands as messages and gets no reply. `chatSendMessage` takes the message flat as its `payload`, like the other commands: `{ command: 'chatSendMessage', payload: { text, channel?, replyTo? } }`. The `chatReactToMessage`, `chatEditMessage` and `chatDeleteMessage` payloads take the `messageId`.

## REST API reference { #rest-api-reference }

All of these settings live in the room configuration, managed with the [OpenVidu Meet REST API](../../embedded/reference/rest-api.md). Their exact ranges and defaults are documented in the [MeetRoomConfig :fontawesome-solid-external-link:{.external-link-icon}](../../embedded/reference/api.html#/schemas/MeetRoomConfig){:target="_blank"} schema.

| Operation          | HTTP Method | Reference                                                                                                                                             |
| ------------------ | ----------- | ----------------------------------------------------------------------------------------------------------------------------------------------------- |
| Get room config    | GET         | [Reference :fontawesome-solid-external-link:{.external-link-icon}](../../embedded/reference/api.html#/operations/roomGetConfig){:target="_blank"}    |
| Update room config | PUT         | [Reference :fontawesome-solid-external-link:{.external-link-icon}](../../embedded/reference/api.html#/operations/roomUpdateConfig){:target="_blank"} |
