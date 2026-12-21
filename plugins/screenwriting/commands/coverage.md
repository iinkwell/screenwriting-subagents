---
description: Get studio-style coverage of your script plus a pacing and stakes read, delivered as one coverage memo and a room discussion. Never changes your pages.
argument-hint: "[script file or scene range, optional]"
---

Give the writer professional coverage of their script. Target: $ARGUMENTS (if empty, use the whole current script).

1. Read `writers-room.md` if it exists. If there's no project setup yet, run the writers-room-setup skill briefly first (format and destination are enough), or ask those two questions.
2. Make sure the script is available as Fountain scene files in `scenes/`. If the writer only has a .fdx or .pdf, run the script-translator skill's ingest step first.
3. Dispatch these agents in parallel, each with the script location and the settings from `writers-room.md`:
   - **story-analyst**: full coverage memo
   - **pacing-diagnoser**: beat positions against the format's targets, and where momentum drops
   - **stakes-escalator**: where tension sags, with options to raise it
4. Save the story analyst's memo to `notes/coverage-<draft or date>.md`, with the pacing and stakes findings added as an appendix.
5. In chat, don't paste three reports. Give the writer:
   - The verdict and grade grid in a short table
   - A short room discussion: where the three readers agreed, where they disagreed, and the one or two changes that would fix the most at once, with page references
   - A link to the saved memo, and an offer to export it as .docx or .pdf

This command only reads the script. Don't change any pages.
