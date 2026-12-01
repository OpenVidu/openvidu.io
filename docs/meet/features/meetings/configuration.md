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

Via the REST API they are the `config.chat.persist` and `config.chat.history` properties of the room configuration (`none`, `current_meeting` and `all_meetings`). Saving the chat requires the OpenVidu Meet server to reach the media nodes over WebRTC, see the [deployment overview](../../deployment/overview.md#chat-saving).

## REST API reference { #rest-api-reference }

All of these settings live in the room configuration, managed with the [OpenVidu Meet REST API](../../embedded/reference/rest-api.md). Their exact ranges and defaults are documented in the [MeetRoomConfig :fontawesome-solid-external-link:{.external-link-icon}](../../embedded/reference/api.html#/schemas/MeetRoomConfig){:target="_blank"} schema.

| Operation          | HTTP Method | Reference                                                                                                                                             |
| ------------------ | ----------- | ----------------------------------------------------------------------------------------------------------------------------------------------------- |
| Get room config    | GET         | [Reference :fontawesome-solid-external-link:{.external-link-icon}](../../embedded/reference/api.html#/operations/roomGetConfig){:target="_blank"}    |
| Update room config | PUT         | [Reference :fontawesome-solid-external-link:{.external-link-icon}](../../embedded/reference/api.html#/operations/roomUpdateConfig){:target="_blank"} |
