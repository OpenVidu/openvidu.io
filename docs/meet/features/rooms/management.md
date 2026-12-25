---
title: "Room creation and management in OpenVidu Meet"
description: "Create, edit, list and delete OpenVidu Meet rooms from the application, configure auto-deletion and appearance, or do it all from the REST API."
page_features:
  - lazyvideo
---

# Creation & Management

Users with permissions to create and manage rooms (admins and room managers) can create, configure, browse and delete rooms from the **"Rooms"** page of the OpenVidu Meet app. Every operation described below can also be performed through the [REST API](#rest-api-reference).

!!! info

    Room member users can only access the rooms that are available to them, as they do not have room management permissions. See

## Create a room { #create-rooms }

Create a new room from the **"Rooms"** page with the **"Create Room"** button. There are two ways to create it:

- **Basic creation**: just give the room a name and create it immediately with default settings.
- **Advanced creation**: open the configuration **wizard** to fine-tune the room before creating it.

<a class="glightbox" href="/media/meet/rooms/management/create-room-basic-dark.mp4" data-type="video" data-gallery="dark"><video class="round-corners lazy-video" src="/media/meet/rooms/management/create-room-basic-dark.mp4#only-dark" preload="none" muted playsinline loop></video></a>
<a class="glightbox" href="/media/meet/rooms/management/create-room-basic-light.mp4" data-type="video" data-gallery="light"><video class="round-corners lazy-video" src="/media/meet/rooms/management/create-room-basic-light.mp4#only-light" preload="none" muted playsinline loop></video></a>

The advanced wizard guides you through the following steps:

| Step             | What you configure                                                                                                                                                                                                |
| ---------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Room Details** | The room **name** and an optional [auto-deletion date](#room-auto-deletion).                                                                                                                                     |
| **Meeting**      | The [meeting configuration](../meetings/configuration.md) (a **participant limit**, a **duration limit** and whether participants join with the **microphone** and **camera** on) and the in-meeting features: **End-to-End Encryption**, **Live Captions**, [**Chat**](../meetings/chat.md) (whether the room saves it and what people who join see) and **Virtual Backgrounds**. |
| **Recording**    | Whether meetings can be [recorded](../recordings/configuration.md#enabling-recordings) and, if so, the [trigger](../recordings/configuration.md#recording-trigger) that starts the recording, its [layout](../recordings/configuration.md#recording-layouts) and [anonymous recording sharing](../recordings/configuration.md#anonymous-recording-sharing). |
| **Live broadcast** | Whether meetings can be [streamed live](../meetings/live-broadcast.md) and, if so, the room's default destinations and the layout of the stream. |
| **Room Access**  | Enable/disable **anonymous** access per role (Moderator / Speaker), allow **all users** to join, [lock the room](../meetings/locked-room.md) so participants wait to be admitted, with an optional message, customize the default permissions of the `Moderator` and `Speaker` [roles](access.md#predefined-roles), and add [room members](../room-members/management.md). |

<a class="glightbox" href="/media/meet/rooms/management/create-room-wizard-dark.mp4" data-type="video" data-gallery="dark"><video class="round-corners lazy-video" src="/media/meet/rooms/management/create-room-wizard-dark.mp4#only-dark" preload="none" muted playsinline loop></video></a>
<a class="glightbox" href="/media/meet/rooms/management/create-room-wizard-light.mp4" data-type="video" data-gallery="light"><video class="round-corners lazy-video" src="/media/meet/rooms/management/create-room-wizard-light.mp4#only-light" preload="none" muted playsinline loop></video></a>

!!! info

    Learn more about access control and the predefined roles in [Room Access](access.md), and about who can create and manage rooms in the [Users](../users/overview.md) feature.

## Edit a room { #edit-rooms }

Reopen the configuration wizard for an existing room from the **"Rooms"** page or the [room details page](#room-details) to change its **meeting**, **recording** and **access** settings, as long as no meeting is currently active.

![Room configuration wizard editing an existing room](../../../assets/images/meet/rooms/management/edit-room-dark.png#only-dark){ .round-corners loading=lazy }
![Room configuration wizard editing an existing room](../../../assets/images/meet/rooms/management/edit-room-light.png#only-light){ .round-corners loading=lazy }

!!! info

    The **room name** and **auto-deletion settings** cannot be modified after a room is created. To change them, delete the room and create a new one with the desired configuration.

## Room status { #room-status }

Every room has a status that controls whether it can host meetings:

- **Open**: the room is available; opening one of its [access links](access.md) and pressing the join button starts a new meeting or joins the ongoing one.
- **Active meeting**: a meeting is currently in progress in the room.
- **Closed**: the room no longer accepts new meetings, but it is kept (along with its recordings).

Managers can **close** or **reopen** a room at any time from the **"Rooms"** page or the [room details page](#room-details).

<a class="glightbox" href="/media/meet/rooms/management/update-room-status-dark.mp4" data-type="video" data-gallery="dark"><video class="round-corners lazy-video" src="/media/meet/rooms/management/update-room-status-dark.mp4#only-dark" preload="none" muted playsinline loop></video></a>
<a class="glightbox" href="/media/meet/rooms/management/update-room-status-light.mp4" data-type="video" data-gallery="light"><video class="round-corners lazy-video" src="/media/meet/rooms/management/update-room-status-light.mp4#only-light" preload="none" muted playsinline loop></video></a>

## List & filter rooms { #list-rooms }

The **"Rooms"** page lists every room available to you, with its owner, status, creation date and auto-deletion date. Above the list it shows how many of those rooms there are in total, in a meeting now, open and closed, and how many reach their auto-deletion date within the next 7 days, naming the first of them. Selecting one of the status figures filters the list by that status, and selecting it again clears the filter. From here you can:

- **Search and filter** rooms by name, status, owner, membership or whether they are open to all OpenVidu Meet users.
- **Copy the room ID**, the identifier the [REST API](#rest-api-reference) and the webhooks refer to the room by.
- **Access** a room, to join the meeting.
- Open the [room details page](#room-details).
- [Edit a room](#edit-rooms) (if no meeting is active) or [change its status](#room-status).
- [Delete rooms](#delete-rooms) individually or in bulk.
- Share [room access links](access.md).

![Rooms page listing rooms with their actions](../../../assets/images/meet/rooms/management/room-list-dark.png#only-dark){ .round-corners loading=lazy }
![Rooms page listing rooms with their actions](../../../assets/images/meet/rooms/management/room-list-light.png#only-light){ .round-corners loading=lazy }

## Room details { #room-details }

Clicking a room opens its **details page**, which shows the room information and available actions such as accessing the room, sharing the access links, editing, closing/reopening, or deleting it. It also organizes the room's content in two tabs:

- **Recordings**: the [recordings](../recordings/overview.md) generated in this room, with play, download, share and delete actions (subject to [recording permissions](../recordings/overview.md#recording-permissions)).
- **Room Members**: the [users and identified guests](../room-members/overview.md) explicitly added to the room. See [Room Members › Creation & Management](../room-members/management.md).

![Recordings tab of a room's detail page](../../../assets/images/meet/rooms/management/room-details-dark.png#only-dark){ .round-corners loading=lazy }
![Recordings tab of a room's detail page](../../../assets/images/meet/rooms/management/room-details-light.png#only-light){ .round-corners loading=lazy }

## Delete rooms { #delete-rooms }

Rooms can be deleted individually or in bulk from the **"Rooms"** page. Deleting a room removes it and all associated data (meetings, members, recordings and the [saved chat](../meetings/chat.md#chat-saving)).

<a class="glightbox" href="/media/meet/rooms/management/delete-room-dark.mp4" data-type="video" data-gallery="dark"><video class="round-corners lazy-video" src="/media/meet/rooms/management/delete-room-dark.mp4#only-dark" preload="none" muted playsinline loop></video></a>
<a class="glightbox" href="/media/meet/rooms/management/delete-room-light.mp4" data-type="video" data-gallery="light"><video class="round-corners lazy-video" src="/media/meet/rooms/management/delete-room-light.mp4#only-light" preload="none" muted playsinline loop></video></a>

!!! warning

    If the room has an **active meeting** or associated **recordings**, the deletion will not proceed immediately. Instead, a dialog will ask you to choose a **deletion policy** to specify how OpenVidu Meet should handle these:

    - For active meetings: whether to force-end the meeting and delete the room, or wait for the meeting to naturally end.
    - For recordings: whether to delete them along with the room, or close the room instead (keeping the recordings).

    If you cancel the policy dialog, the deletion is cancelled.

!!! info

    The chat messages a room has saved are deleted only together with the room. [Removing a member](../room-members/management.md) from a room keeps the messages they sent: the chat shows them with the name the member had and the label **Former member**.

### Room auto-deletion

Rooms can be configured with an **auto-deletion date**. You can set this date when [creating a room](#create-rooms). This helps keeping OpenVidu Meet clean and organized, avoiding clutter from old rooms that are no longer needed.

![Auto-deletion date setting when creating a room](../../../assets/images/meet/rooms/management/room-auto-deletion-dark.png#only-dark){ .control-height .round-corners loading=lazy }
![Auto-deletion date setting when creating a room](../../../assets/images/meet/rooms/management/room-auto-deletion-light.png#only-light){ .control-height .round-corners loading=lazy }

### Room auto-deletion policies

When the auto-deletion date is reached, the room will be deleted. The **Auto-deletion policies** determine how to handle active meetings and stored recordings when the room is being processed for deletion due to its auto-deletion date. You can set these policies when [creating a room](#create-rooms):

- **Active meetings policy**
    - `Force`: the meeting will be immediately ended without waiting for participants to leave, and the room will be deleted.
    - `When meeting ends`: the room will be deleted after the active meeting ends.
- **Recordings policy**
    - `Force`: the room and all its recordings will be deleted.
    - `Close`: the room will be closed (no more meetings will be allowed in it) instead of deleted, maintaining its recordings.

![Auto-deletion policy options for the room and its recordings](../../../assets/images/meet/rooms/management/room-auto-deletion-policies-dark.png#only-dark){ .control-height .round-corners loading=lazy }
![Auto-deletion policy options for the room and its recordings](../../../assets/images/meet/rooms/management/room-auto-deletion-policies-light.png#only-light){ .control-height .round-corners loading=lazy }

## Room Appearance { #room-appearance }

The visual appearance of your rooms (the color scheme of the meeting view) is configured **globally** for the whole app from the **"Configuration"** page of the OpenVidu Meet app — not per room. The color scheme you set there applies to every room.

!!! info

    Room appearance can only be changed by **admin** users from the **"Configuration"** page. Unlike the rest of the room settings, it **cannot** be modified through the REST API.

![Room appearance settings in the Configuration page](../../../assets/images/meet/rooms/management/room-appearance-dark.png#only-dark){ .round-corners loading=lazy }
![Room appearance settings in the Configuration page](../../../assets/images/meet/rooms/management/room-appearance-light.png#only-light){ .round-corners loading=lazy }

Turn on **"Use my own visual design"** and choose a **Light** or a **Dark** base, which keeps the text readable over your colors. Then set each color separately:

- **Meeting background**: background color of the meeting view.
- **Main controls**: colors for the main control buttons (mic, camera, etc.)
- **Secondary elements**: colors for logos, icons, borders and subtle details.
- **Highlights & accents**: colors for active states and highlighted items.
- **Panels & dialogs**: background color for side panels and dialog boxes.

Each color starts at the default of the base. Pick it with the color picker, or type it as a hexadecimal value (`#RGB`, `#RGBA`, `#RRGGBB` or `#RRGGBBAA`), so it can also carry transparency. A live preview of the meeting shows the result as you go.

Press **"Save Changes"** to apply the colors, or **"Reset Colors"** to go back to the saved ones. Turning off the switch of a saved custom design is applied at once, without saving.

## REST API reference { #rest-api-reference }

All of these operations can also be performed programmatically with the [OpenVidu Meet REST API](../../embedded/reference/rest-api.md). See the [REST API specification :fontawesome-solid-external-link:{.external-link-icon}](../../embedded/reference/api.html){:target="_blank"} for the full list of available endpoints, request bodies and response schemas.

| Operation                           | HTTP Method | Reference                                                                                                                                             |
| ----------------------------------- | ----------- | ----------------------------------------------------------------------------------------------------------------------------------------------------- |
| Create a room                       | POST        | [Reference :fontawesome-solid-external-link:{.external-link-icon}](../../embedded/reference/api.html#/operations/roomCreate){:target="_blank"}       |
| List rooms                          | GET         | [Reference :fontawesome-solid-external-link:{.external-link-icon}](../../embedded/reference/api.html#/operations/roomList){:target="_blank"}         |
| Bulk delete rooms                   | DELETE      | [Reference :fontawesome-solid-external-link:{.external-link-icon}](../../embedded/reference/api.html#/operations/roomBulkDelete){:target="_blank"}  |
| Get a room                          | GET         | [Reference :fontawesome-solid-external-link:{.external-link-icon}](../../embedded/reference/api.html#/operations/roomGet){:target="_blank"}          |
| Delete a room                       | DELETE      | [Reference :fontawesome-solid-external-link:{.external-link-icon}](../../embedded/reference/api.html#/operations/roomDelete){:target="_blank"}       |
| Get room config                     | GET         | [Reference :fontawesome-solid-external-link:{.external-link-icon}](../../embedded/reference/api.html#/operations/roomGetConfig){:target="_blank"}    |
| Update room config                  | PUT         | [Reference :fontawesome-solid-external-link:{.external-link-icon}](../../embedded/reference/api.html#/operations/roomUpdateConfig){:target="_blank"} |
| Update roles permissions for a room | PUT         | [Reference :fontawesome-solid-external-link:{.external-link-icon}](../../embedded/reference/api.html#/operations/roomUpdateRoles){:target="_blank"}  |
| Update room access config           | PUT         | [Reference :fontawesome-solid-external-link:{.external-link-icon}](../../embedded/reference/api.html#/operations/roomUpdateAccess){:target="_blank"} |
| Update room status                  | PUT         | [Reference :fontawesome-solid-external-link:{.external-link-icon}](../../embedded/reference/api.html#/operations/roomUpdateStatus){:target="_blank"} |
