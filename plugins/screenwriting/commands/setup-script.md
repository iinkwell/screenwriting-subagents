---
description: Set up a new screenwriting project in a few plain-English questions - format, page target, where it's going, how much the room may touch your pages, and your voice samples. Rerun any time to change an answer.
argument-hint: "[optional: a note about the project]"
---

Use the writers-room-setup skill to interview the writer and set up this project. Context they gave: $ARGUMENTS

If `writers-room.md` already exists, show the current settings in a short list and ask what they want to change instead of starting over.

If the writer shares a script file during setup, ingest it with the script-translator skill. If they add voice samples to `my-voice/`, run the voice-calibration skill before finishing.
