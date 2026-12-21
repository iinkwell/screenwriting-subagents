---
description: Punch up a scene or sequence with a dialogue, comedy, and character-voice pass. Notes and alternate lines by default; revision pages only if you've allowed them.
argument-hint: "[scene number, slugline, or page range]"
---

Run a punch-up pass on: $ARGUMENTS (if empty, ask which scene or pages, offering the scene list from `scenes/index.md`).

1. Read `writers-room.md` for the edit mode and tone, and `my-voice/voice-profile.md` if it exists. If the script only exists as .fdx or .pdf, run the script-translator skill's ingest step first.
2. Run in this order, because each pass builds on the last:
   - **dialogue-specialist**: subtext, rhythm, and on-the-nose lines
   - **comedy-punch-up**: jokes, buttons, runners, and escalation, with alternates for every changed line (skip for straight drama unless the writer asks)
   - **voice-differentiator**: confirm each character still sounds like themselves after the first two passes
3. What to deliver depends on the edit mode:
   - **Notes only** (default): in chat, give the strongest changes as ORIGINAL → OPTION lines with a one-line reason each, plus three to five alternates for the key jokes. Don't touch any files except an optional `notes/punch-up-<scene>.md`.
   - **Revision pages**: write the revised scene to `revisions/<next color>/<scene file>.md`, side by side with the original, with a reason for every change. Ask before applying it.
   - **Direct**: edit the scene file, then list what changed.
4. End by offering to `/compile` the scene or script when the writer is happy.
