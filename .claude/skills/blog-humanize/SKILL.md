---
name: blog-humanize
description: Rewrite an OpenVidu blog draft (full post or a section) so it stops reading as AI-generated — varied structure, no morals or recap endings, no invented first person, no sales tone, nothing internal in generic posts. Use after blog-write and before blog-review, or whenever a draft "smells like AI". Trigger phrases like "humanize this post", "humaniza el texto", "it sounds like AI", "less AI smell", "make it sound human".
metadata:
  internal: true
---

# OpenVidu Blog Humanizer

Take a draft that already says the right things and make it read as written by the engineer who
did the work. You change **how** it is told, never **what** is true.

It sits between `blog-write` and `blog-review`. Naming, frontmatter, links and media stay as
[`../blog-write/references/conventions.md`](../blog-write/references/conventions.md) says; this
skill does not touch them.

## What gives a text away

Readers do not spot AI by its vocabulary first. They spot it by its **shape**. StoryScope
(Russell et al., arXiv 2604.03136, 2026) told AI fiction from human fiction with narrative
features alone, and the findings carry over to a technical post:

| What the study found in AI text | What it looks like in a post |
|---|---|
| The narrator states the theme (77% of AI stories, 52% of human ones) | A sentence that explains the lesson of the section, a thesis repeated in the intro, the middle and the end |
| Tidy, single-track plots; 79% have no subplot (57% for humans) | Every section the same shape and length, no digression, no detail that is there only because it happened |
| Everything gets resolved | Each section closed with a conclusion, a final recap list, no open question left |
| Told in chronological order | Problem, history, options, solution, pitfalls, takeaways, always in that order |
| All models write alike; people vary | A post that could be swapped with any other post on the blog |

## The rules

**Structure**

- Do not give every section the same skeleton. Let one be a table with two lines around it, another
  open with the image, another be a single long paragraph.
- Do not close sections with a moral or a punchline. If the last sentence of a section only
  restates it, delete it.
- No recap list and no "conclusion" that repeats the post. End on the last thing worth saying,
  even if it is a caveat, then the link.
- Leave open what is open. A pending decision, an awkward part, something that still fails: say
  it and do not resolve it for the reader.
- Break the chronology when it helps. Starting from the result or from a measurement and going
  back to how it happened is fine.
- Keep small digressions next to the thing they belong to instead of collecting them in a
  "pitfalls" section.
- Lists only for things that are really a list. Three bullets with a bold lead-in each is the
  most recognisable pattern there is; write it as prose.

**Voice**

- Write like an engineer sharing notes: concrete commands, real numbers, honest caveats (what is
  slow, what costs money, when not to do it this way).
- Use contractions where a person would ("isn't", "don't", "that's").
- No hype adjectives ("seamless", "powerful", "effortless"), no rhetorical triads, no
  "it's not X, it's Y" constructions, no em-dash cadence.
- No sales pitch. OpenVidu gets one restrained link at the end.
- Sober intros: say what the post does. Do not dramatise the reader's pain.
- Paragraph and sentence length should vary because the content varies, not on a pattern.

**First person**

- Ask which voice the post takes if the author has not said: **impersonal** (the default for
  how-to and deployment guides) or **"we"** (for posts the author calls personal).
- Never invent a feeling, an opinion or an anecdote for the author ("I expected…", "what
  convinced me…", "a side effect we didn't plan for"). If a sentence needs one, ask the author
  and write down what they say.
- Every first-person statement must be traceable to something the author said or to the repos.
  List the ones that are not, and hand them back for confirmation.

**Generic posts**

Some posts are meant to rank outside WebRTC searches and to be useful to anyone with the same
problem. In those:

- Nothing internal: no unreleased tools, no internal command or file names, no product-specific
  vocabulary where a generic word exists ("workers", not "media nodes").
- Describe the mechanism, not our implementation of it ("whatever renders the templates: a
  command-line tool, a pipeline script, a template engine").
- OpenVidu appears as the place where it happened, in a sentence or two, and in the closing link.
- Do not claim something is better in general when it was only the team's choice. Write it as
  their position ("we'd still pick…") unless there is a measurement behind it.

**Length**

A post may run from 6 to 12 minutes of reading and may leave the standard outline when the
content asks for it. Do not pad to reach a length and do not trim real content to fit one.

## Procedure

1. Read the whole draft and the last one or two posts by the same author, for their own voice.
2. Mark every sentence that states a lesson, closes a section or repeats the thesis. Delete
   them and see if anything is missing. Usually nothing is.
3. Look at the outline as a list of section shapes. If they repeat, merge, split or reorder
   until they do not.
4. Rewrite the prose with the voice rules. Keep every fact, number, command, link and image.
5. Sweep:
   ```bash
   grep -nEi 'seamless|powerful|effortless|robust|leverage|—' <post>
   grep -nE "\b(I|my|me)\b" <post>            # and we|our when the post is impersonal
   grep -nEi "not (just|only) .*, (it's|but)" <post>
   ```
6. Run `ovweb lint` and `mkdocs build --strict` (zero WARNINGs), as for any edit to a post.

## Do not change

- Facts, numbers and dates. If one looks wrong, flag it; do not smooth it over.
- Frontmatter, the `<!-- more -->` tag, link forms, image paths and code blocks.
- A published post's meaning without setting `date.updated` (see the conventions).

## Output

The rewritten post or section, then a short note with:

- What changed in the structure, in one line per change.
- Every sentence that speaks for the author and needs their confirmation.
- Anything left open on purpose, so `blog-review` does not "fix" it back.
