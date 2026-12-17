---
title: "Chat in OpenVidu Meet"
description: "The chat of an OpenVidu Meet meeting: mentions, replies, reactions, editing, a chat only for moderators, saved history and its API."
---

# Chat

Keep the conversation inside the meeting. With the **chat**, participants ask questions, share links and react without interrupting whoever is speaking, and nothing gets lost: every room **saves its messages**, so people who join late or reconnect find the conversation waiting for them. Moderators get **a private chat of their own** to coordinate behind the scenes, and your application can **plug the chat into your product** with commands, events, webhooks and the REST API.

![Chat panel with a reply, a mention, reactions and an edited message](../../../assets/images/meet/meetings/chat/chat-panel-dark.webp#only-dark){ .round-corners loading=lazy }
![Chat panel with a reply, a mention, reactions and an edited message](../../../assets/images/meet/meetings/chat/chat-panel-light.webp#only-light){ .round-corners loading=lazy }

## Writing messages { #writing-messages }

Messages can be up to 500 characters, and the chat opens from the toolbar in one click. While someone writes, the others see **who is typing** above the input, so nobody talks over an answer that is already on its way.

### Mentions { #chat-mentions }

Type `@` to bring someone into the conversation, or **@meeting** to address everybody. Mentioned people see the message highlighted and, if their chat is closed, hear a sound and get a notice they can answer on the spot, without leaving the video.

![Notice of a mention with a field to reply, with the chat panel closed](../../../assets/images/meet/meetings/chat/chat-mention-notice-dark.webp#only-dark){ .round-corners loading=lazy }
![Notice of a mention with a field to reply, with the chat panel closed](../../../assets/images/meet/meetings/chat/chat-mention-notice-light.webp#only-light){ .round-corners loading=lazy }

### Replies { #chat-replies }

Answer a specific message and its quote travels with your reply, so the thread stays clear in a busy chat. Click the quote to jump to the original, even when it comes from an earlier meeting.

### Emoji { #chat-emoji }

A picker with every Unicode emoji, search and skin tones, in the language of the meeting. It is served by your own OpenVidu Meet server, so nothing is loaded from third parties. It is hidden on phones, whose keyboard already has emoji.

## Reacting, editing and deleting { #message-actions }

Participants react to messages, fix their own and remove them; moderators can clean up anyone's.

| Action     | How                                                                                                     | Who                                                                    |
| ---------- | ------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------- |
| **React**  | Pick one of the eight [reactions of the meeting](reactions.md); use it again to remove it.              | Anyone who can write the chat                                          |
| **Edit**   | **Edit** in the message menu, or the up arrow in the empty input. The message is marked **edited** and nobody is notified. | The author                                             |
| **Delete** | **Delete** in the message menu. The message stays in place as **This message was deleted**, with no text. | The author, or moderators with `chatAdmin` for anyone's messages     |

Members and users can act on their messages from any meeting. An **anonymous** participant gets a new identity each time they join, so only on those sent since they joined.

## Moderators chat { #moderators-chat }

Some conversations are not for the whole meeting: admitting someone, cutting a question, giving the floor. Every room with chat has a second one that only moderators read and write, so they can coordinate while the meeting goes on. It needs no setup and no extra permission.

A moderator opens the chat panel on a list of both chats, each with its unread count. Everyone else goes straight to the chat with everyone.

![Chat panel of a moderator with the list of the two chats](../../../assets/images/meet/meetings/chat/moderators-chat-list-dark.webp#only-dark){ .round-corners loading=lazy }
![Chat panel of a moderator with the list of the two chats](../../../assets/images/meet/meetings/chat/moderators-chat-list-light.webp#only-light){ .round-corners loading=lazy }

![Conversation in the moderators chat](../../../assets/images/meet/meetings/chat/moderators-chat-dark.webp#only-dark){ .round-corners loading=lazy }
![Conversation in the moderators chat](../../../assets/images/meet/meetings/chat/moderators-chat-light.webp#only-light){ .round-corners loading=lazy }

- **Who has it.** Moderators. A member who has the moderator role but whose [custom permissions](../room-members/management.md#edit-a-member) remove any permission of the room's [moderator role](../rooms/access.md#moderator) counts as a speaker and does not have it.
- **Role changes apply live.** A participant [promoted to moderator](role-management.md) gets the chat without rejoining, and one who loses the role loses it at once.
- **Same features, same history.** Mentions, replies, reactions, edits and deletions work as in the other chat, and its messages are saved or not together with it.

## Saving the chat { #chat-saving }

Conversations outlive the meeting. By default a room **saves its chat**, with its edits, replies, mentions and reactions, so nothing said is lost and whoever joins late is caught up. Rooms that existed before OpenVidu Meet 3.11.0 keep not saving it.

**People who join the meeting see** decides how much they are caught up on:

| Answer                                  | What a participant sees                                                                                                                         |
| --------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------- |
| **No messages from before they joined** | Only what is written while they are in the meeting.                                                                                             |
| **Messages from the current meeting**   | The whole conversation of the meeting in progress. This is the default.                                                                         |
| **Messages from all meetings**          | The conversation of the meeting in progress and, scrolling up, those of the room's earlier meetings, each under the day it started.            |

Saved messages stay on the server until the [room is deleted](../rooms/management.md#delete-rooms), even if saving is later turned off, and a moderator with `chatAdmin` can delete them one by one. Removing a member keeps their messages under the name they had, labelled **Former member**; those of anonymous participants show **Anonymous**.

If you prefer the server not to keep conversations, turn saving off: messages then exist only while the meeting lasts, and the chat panel tells participants so. Rooms with [end-to-end encryption](e2e-encryption.md) never save their chat.

## Who can use the chat { #who-can-use-the-chat }

| Permission  | What it allows                                                              | Moderator            | Speaker              |
| ----------- | --------------------------------------------------------------------------- | -------------------- | -------------------- |
| `chatRead`  | Read the chat                                                               | :material-check:     | :material-check:     |
| `chatWrite` | Write, reply, react, edit and delete one's own messages. Needs `chatRead`   | :material-check:     | :material-check:     |
| `chatAdmin` | Delete other participants' messages. Needs `chatRead` and `chatWrite`       | :material-check:     | :material-close:     |

These are the defaults of the [predefined roles](../rooms/access.md#predefined-roles). They can be changed in the room's role permissions or in a member's [custom permissions](../room-members/management.md#edit-a-member). The [moderators chat](#moderators-chat) has no permission of its own.

## Enable or disable the chat for a room { #enable-or-disable }

The chat is on by default in every new room. In the **Features** section of the **Meeting** step of the room wizard, when [creating](../rooms/management.md#create-rooms) or [editing](../rooms/management.md#edit-rooms) a room, you can:

- Turn the **Chat** off for that room.
- Choose whether to **Save the room's chat**.
- Decide what **People who join the meeting see**: nothing from before they joined, the current meeting or all meetings, as described in [Saving the chat](#chat-saving).

The two saving options are available only while the chat is on, and keep their value while it is off. A change applies from the next meeting of the room: a meeting keeps the configuration it started with.

The same settings are available from your application when creating or updating a room through the [REST API :fontawesome-solid-external-link:{.external-link-icon}](../../embedded/reference/api.html#/schemas/MeetRoomConfig){:target="_blank"}, in the `config.chat` object.

![Chat settings in the Meeting step of the room wizard](../../../assets/images/meet/meetings/chat/room-wizard-chat-dark.webp#only-dark){ .control-height .round-corners loading=lazy }
![Chat settings in the Meeting step of the room wizard](../../../assets/images/meet/meetings/chat/room-wizard-chat-light.webp#only-light){ .control-height .round-corners loading=lazy }

## From your application { #embedded }

Make the chat part of your product. When OpenVidu Meet is [embedded](../../embedded/intro.md), your page uses the chat as the local participant, with the permissions they have, through these [commands](../../embedded/reference/webcomponent.md#commands):

- `chatSendMessage` sends a message, also as a reply to another. It goes to the chat with everyone unless its `channel` is `moderators`, which only a moderator can use. Its text can [mention participants](../../embedded/reference/webcomponent.md#chat-mentions).
- `chatReactToMessage` adds or removes the participant's reaction to a message.
- `chatEditMessage` replaces the text of one of the participant's own messages.
- `chatDeleteMessage` deletes a message, without asking for confirmation.

The `chatMessageReceived`, `chatMessageUpdated`, `chatMessageDeleted` and `chatMessageReactionsChanged` [events](../../embedded/reference/webcomponent.md#events) tell the host about every change of the chats the participant can read, in every room with chat, saved or not and also encrypted. Messages loaded from the history send none. The `channel` of each event says which chat it is about: `all` or `moderators`.

```javascript
const openviduMeet = document.querySelector('openvidu-meet');

openviduMeet.on('chatMessageReceived', (message) => {
	console.log(message.channel, message.messageId, message.text);
});

const result = await openviduMeet.chatSendMessage({ text: 'Hello, @meeting!' });

if (result.success) {
	await openviduMeet.chatReactToMessage({ messageId: result.data.messageId, reaction: 'thumbs_up' });
} else {
	console.error(result.error.code, result.error.message);
}
```

The result of `chatSendMessage` carries the message it sent, so the host knows its `messageId` without waiting for the event. See [what a chat message carries](../../embedded/reference/webcomponent.md#chat-message) for its fields.

## REST API and webhooks { #rest-api-reference }

A backend writes in the chat of a running meeting with the [Meetings REST API](../../embedded/reference/rest-api.md). What it sends is a **system message**: participants see it as a centred notice without a sender name and, with the panel closed, as a **Notice** notification. With `channel` `moderators` it goes to the moderators chat, also when no moderator is in the meeting.

This operation only accepts the [API key](../../embedded/reference/rest-api.md#generate-an-api-key). Each call sends a new message: repeating one, for example to retry after a timeout, shows the message twice.

| Operation                  | HTTP Method | Reference |
| -------------------------- | ----------- | --------- |
| Send a message to the chat | POST        | [Reference :fontawesome-solid-external-link:{.external-link-icon}](../../embedded/reference/api.html#/operations/chatSendMessage){:target="_blank"} |
| Get room config            | GET         | [Reference :fontawesome-solid-external-link:{.external-link-icon}](../../embedded/reference/api.html#/operations/roomGetConfig){:target="_blank"} |
| Update room config         | PUT         | [Reference :fontawesome-solid-external-link:{.external-link-icon}](../../embedded/reference/api.html#/operations/roomUpdateConfig){:target="_blank"} |

### Webhooks { #webhooks }

In a room that saves its chat, the server sends a [webhook](../../embedded/reference/webhooks.md) for every change it stores, in either chat:

- [`chatMessageReceived` :fontawesome-solid-external-link:{.external-link-icon}](../../embedded/reference/api.html#/webhooks/chatMessageReceivedWebhook){:target="_blank"}: a new message, of a participant or of the system.
- [`chatMessageUpdated` :fontawesome-solid-external-link:{.external-link-icon}](../../embedded/reference/api.html#/webhooks/chatMessageUpdatedWebhook){:target="_blank"}: a message was edited.
- [`chatMessageDeleted` :fontawesome-solid-external-link:{.external-link-icon}](../../embedded/reference/api.html#/webhooks/chatMessageDeletedWebhook){:target="_blank"}: a message was deleted.
- [`chatMessageReactionsChanged` :fontawesome-solid-external-link:{.external-link-icon}](../../embedded/reference/api.html#/webhooks/chatMessageReactionsChangedWebhook){:target="_blank"}: the reactions of a message changed.

Rooms that do not save their chat and rooms with [end-to-end encryption](e2e-encryption.md) send none.
