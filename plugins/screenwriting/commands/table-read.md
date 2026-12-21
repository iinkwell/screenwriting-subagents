---
description: Hear how your script plays aloud before a real table read, and see where it runs long. Flags tongue-twisters, unclear speaker changes, flat lines, and proposed trims against your page target.
argument-hint: "[script file or scene range, optional]"
---

Run a virtual table read on: $ARGUMENTS (if empty, the whole current script).

1. Read `writers-room.md` for the target length and edit mode. If the script only exists as .fdx or .pdf, run the script-translator skill's ingest step first.
2. Dispatch in parallel:
   - **table-read-simulator**: everything that won't play aloud, with a per-scene rating
   - **line-trimmer**: in proposal mode only. Ask it to report proposed cuts and the page count they'd save, against the target in `writers-room.md`, and not to edit files.
3. Deliver in chat:
   - Current estimated length vs. target
   - Scenes that will stall the room, with the reason
   - The ten most important read-aloud fixes as ORIGINAL → SUGGESTION lines
   - Proposed trims, grouped by how many pages each saves
4. Save the full report to `notes/table-read-<draft or date>.md`.
5. If edit mode allows revisions and the writer says yes, apply the chosen trims as revision pages (or directly, in direct mode).
