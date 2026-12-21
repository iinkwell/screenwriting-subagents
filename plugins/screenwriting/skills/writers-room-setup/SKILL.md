---
name: writers-room-setup
description: Set up a screenwriting project for the iinkwell writers' room by interviewing the writer in plain English and writing their project settings file (writers-room.md) for them. Use when a writer starts a new project, runs /setup-script, or when an agent needs settings that don't exist yet. The writer never has to edit a config file by hand.
---

# Writers' room setup

Interview the writer, then write `writers-room.md` at the project root. Every agent in the room reads that file first.

## How to interview

- Ask in plain English, a few questions at a time, never as a form. Use the question tool with clickable options when one is available.
- Skip anything you can already tell from files in the project (for example, read an existing script's title page and page count).
- Offer a sensible default for every question so the writer can say "whatever's normal."
- Never mention config files, YAML, or Markdown. Say "I'll remember this for the project."

## What to ask

1. What are you writing? Feature, half-hour, hour-long, limited series, animated, short, stage play, audio drama, or something else. For TV: pilot or episode of an existing show?
2. Working title, and genre and tone in a few words ("grounded thriller", "absurd workplace comedy").
3. Target length. Defaults: feature 95 to 110 pages, half-hour 28 to 32, hour-long 52 to 60, animated half-hour 30 to 35.
4. Where is it going? Spec for reps or contests, a network, a streamer, cable, a film festival, or self-produced. This sets standards and practices and the budget sense.
5. Where's the script now? Nothing yet, an outline, pages in Final Draft, a Fountain file, or a PDF. If they have a file, ask them to drop it in, then use the script-translator skill to ingest it.
6. How much should the room touch your pages? Explain the three modes in one line each:
   - **Notes only** (default): the room gives notes, options, and sample lines, and never changes your pages.
   - **Revision pages**: the room writes proposed rewrites as colored revision pages next to your script, with a reason for every change, and you approve them.
   - **Direct**: the room edits the scene files directly. You can always undo from the revision history.
7. Do you have past scripts that sound like you? If yes, ask them to drop two or three into `my-voice/`, then run the voice-calibration skill.
8. Anything the room should always or never do? (Examples: "never touch the cold open", "no voiceover", "keep it PG-13".)

## The file to write

Write `writers-room.md` in this shape, filling in their answers and leaving out what doesn't apply:

```markdown
# Writers' room settings

- Project: <working title>
- Format: <format>
- Genre and tone: <genre and tone>
- Target length: <pages>
- Destination: <spec, network, streamer, and so on>
- Standards target: <broadcast, basic cable, premium, streaming, theatrical rating, or kids>
- Edit mode: notes-only | revision-pages | direct
- Script source: <original file in scripts/, and its format>
- Export format: <fdx | fountain | pdf | docx>
- Voice samples: <yes, in my-voice/ | none>

## Always
- <rules>

## Never
- <rules>
```

Create the project folders if they're missing: `scripts/`, `scenes/`, `bible/`, `outlines/`, `notes/`, `revisions/`, `exports/`, `my-voice/`.

If the project has a `CLAUDE.md`, add one line to it: `Read writers-room.md before any screenwriting work.` If it doesn't, create `CLAUDE.md` with that line.

## Finish

Tell the writer in two or three sentences what you set up, and list the commands they can use next: `/coverage`, `/punch-up`, `/table-read`, `/pitch-kit`, and `/compile`. They can rerun `/setup-script` any time to change an answer.
