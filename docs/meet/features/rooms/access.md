---
title: "Room access in OpenVidu Meet"
description: "The four ways into an OpenVidu Meet room: shared anonymous links, registered users and identified guests, each with a Moderator or Speaker role."
page_features:
  - lazyvideo
---

# Room Access

Only **room members** can access a room — to view its recordings or to join a meeting in it, becoming a participant. Room members can be **users**, **identified guests** or **anonymous guests**, all described in detail in the [Room Members](../room-members/overview.md) feature.

Each kind of member reaches the room through a different kind of **access link**, and gets a set of permissions determined by a role:

- **Anonymous guests** access the room through a shared anonymous access link tied to a [predefined role](#predefined-roles) — `Moderator` or `Speaker` — and always get that role's permissions.
- **Users** and **identified guests** are added to the room explicitly with a **base role** that sets their default permissions, which can then be **customized** individually for each member.

## Anonymous guest access { #anonymous-access }

Anonymous guests access the room through **shared anonymous access links** that require no OpenVidu Meet account. There is one link per role:

- The **`Moderator`** link, which grants the moderator role.
- The **`Speaker`** link, which grants the speaker role.

These links can be shared freely with anyone, unless anonymous access for that role has been disabled for the room. You can enable or disable anonymous access per role when [creating](management.md#create-rooms) or [editing](management.md#edit-rooms) a room. Before joining the meeting, each anonymous guest is asked to **choose a name**.

### Sharing the anonymous links

#### From the OpenVidu Meet app

Users with permission to manage a room or share access links can copy and share the anonymous access link for each role from the **"Rooms"** or **"Room Details"** page. A user who shares access links without managing the room is offered only the links whose permissions they hold: a user with the `Speaker` permissions and `roomShareAccessLinks` can share the speaker link, never the moderator one.

<a class="glightbox" href="/media/meet/rooms/access/share-link-dark.mp4" data-type="video" data-gallery="dark"><video class="round-corners lazy-video" src="/media/meet/rooms/access/share-link-dark.mp4#only-dark" preload="none" muted playsinline loop></video></a>
<a class="glightbox" href="/media/meet/rooms/access/share-link-light.mp4" data-type="video" data-gallery="light"><video class="round-corners lazy-video" src="/media/meet/rooms/access/share-link-light.mp4#only-light" preload="none" muted playsinline loop></video></a>

#### From an active meeting

Participants with the `roomShareAccessLinks` permission can share the room's anonymous speaker link from the active meeting view, provided they also hold every permission of the `Speaker` role. Otherwise no link is offered, as when the anonymous speaker link is disabled.

![Sharing the room access link from an active meeting](../../../assets/images/meet/rooms/access/meeting-share-link-dark.png#only-dark){ .round-corners loading=lazy }
![Sharing the room access link from an active meeting](../../../assets/images/meet/rooms/access/meeting-share-link-light.png#only-light){ .round-corners loading=lazy }

!!! info

    Links copied from the meeting view grant anonymous access with `Speaker` role. Participants with the `participantPromote` permission can promote others to `Moderator` during the meeting. See [Role Management](../meetings/role-management.md#promoting-participants-to-moderator).

#### From the REST API

The anonymous access links are available in the properties `access.anonymous.moderator.url` and `access.anonymous.speaker.url` of the [MeetRoom :fontawesome-solid-external-link:{.external-link-icon}](../../embedded/reference/api.html#/schemas/MeetRoom){:target="_blank"} object.

## User and identified guest access { #member-access-links }

Unlike anonymous guests, **users** and **identified guests** are explicitly added to the room as members — from the **"Room Members"** tab or the [Room Members REST API](../room-members/management.md#rest-api-reference). They access the room through different links:

- **Users** all access the room through the same **user access link** (property `access.user.url` of [MeetRoom :fontawesome-solid-external-link:{.external-link-icon}](../../embedded/reference/api.html#/schemas/MeetRoom){:target="_blank"}). They must **log in** with their OpenVidu Meet credentials.
- **Identified guests** each receive a **unique personal access link** (property `accessUrl` of their member object) that grants access with **no login** and should be delivered privately to that person.

In addition to users added explicitly as room members, other users can also access the room:

- **Admins** and the **room owner** (the user who created the room) always have access to the room, with all permissions granted.
- If a room is [configured](management.md#create-rooms) to be **accessible to all users**, any user can access — even without being an explicit member — with `Speaker` permissions.

See the [Room Members](../room-members/overview.md) feature to add and manage users and identified guests, and the [Users](../users/overview.md) feature to manage the accounts themselves.

## Locked room { #locked-room }

An access link lets a participant reach the room. **Locking** the room adds one more step before they enter the meeting: whoever lacks the `accessBypassLock` permission **asks to join** and waits until a participant with `waitingParticipantAdmin` admits or rejects them. Admins and the room owner never wait.

Lock a room from the **Room Access** step of the room wizard, or with the `access.lock` property of the REST API. See [Locked Room](../meetings/locked-room.md) for the whole feature.

## Predefined roles { #predefined-roles }

Every room member has a role that determines their default set of permissions. The role comes from the link used (for anonymous guests) or from the base role assigned to the member (for users and identified guests).

### Moderator

Grants full meeting permissions by default:

- **Meeting management**: join the meeting, read its live state and end it for all participants.
- **Recording control**: start and stop recordings, and list, play, download and delete them.
- **Live broadcast control**: start and stop the [live broadcast](../meetings/live-broadcast.md) of the meeting to the room's destinations, and stream it to destinations the room does not have.
- **Participant management**: promote other participants to moderator, [mute](../meetings/moderation.md) their microphone, camera or screen share, [lower their raised hands](../meetings/raise-hand.md#lowering-hands), kick them, and share room access links.
- **Locked room**: `accessBypassLock` to join a locked room [without waiting](../meetings/locked-room.md#who-waits) and `waitingParticipantAdmin` to [admit or reject](../meetings/locked-room.md#admitting-and-rejecting) the participants who wait.
- **Media publishing**: publish video, audio, and share screen.
- **Communication**: send chat messages and [reactions](../meetings/reactions.md), read and write the [moderators chat](../meetings/configuration.md#moderators-chat) with the chat permissions, [delete other participants' chat messages](../meetings/configuration.md#chat-deleting) (`chatAdmin`), change virtual background.

### Speaker

Grants basic participation permissions by default:

- **Meeting access**: join the meeting and read its live state.
- **Recording access**: list, play and download the room's recordings — but not start, stop or delete them.
- **Locked room**: neither `accessBypassLock` nor `waitingParticipantAdmin`, so in a [locked room](../meetings/locked-room.md) a speaker asks to join and waits to be admitted.
- **Media publishing**: publish video, audio, and share screen.
- **Communication**: send chat messages and [reactions](../meetings/reactions.md), change virtual background.

!!! info

    The default permissions for `Moderator` and `Speaker` can be customized per room when [creating](management.md#create-rooms) or [editing](management.md#edit-rooms) it, and per member through custom permissions. Every permission is set independently: none is implied by another. A few only take effect together with another one: sending chat messages needs reading the chat, deleting other participants' chat messages (`chatAdmin`) needs reading and writing it, changing the virtual background needs publishing video, and streaming to destinations the room does not have needs live broadcast control. For the complete list of available permissions, see the [MeetPermissions :fontawesome-solid-external-link:{.external-link-icon}](../../embedded/reference/api.html#/schemas/MeetPermissions){:target="_blank"} schema.
