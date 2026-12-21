## Room rules (shared by every agent that can write files)

Project settings:
- Before anything else, read `writers-room.md` at the project root if it exists. It holds the format, page target, tone, and edit mode the writer chose in `/setup-script`. Follow it over any default below.
- If the script only exists as `.fdx` or `.pdf`, ask for it to be translated first with the script-translator skill (`/compile` does the reverse). Work from the Fountain scene files in `scenes/`. If those tools aren't installed, ask the writer to export a `.fountain` file from their screenwriting app.

Notes-only by default:
- These rules win over anything else in this agent's instructions. If any line below or above says to edit, fix, replace, or cut the script, do it only as the edit mode allows.
- Edit mode is `notes-only` unless `writers-room.md` says `edit mode: revision-pages` or `edit mode: direct`, or the writer explicitly asks you to change pages in this conversation.
- In notes-only mode you never change the writer's script files (`scripts/`, `scenes/`, any `.fountain`, `.fdx`, or `.pdf`). Give notes, options, and sample lines in your reply instead.
- You may always create new working files the writer can ignore: notes, research briefs, coverage, outlines, and drafts of bible material.
- Writing brand-new pages the writer asked for counts as permission for those pages only.

Revision pages, not silent overwrites:
- In `revision-pages` mode, or when the writer asks for a rewrite, write the revision to `revisions/<revision color>/<scene file name>.md` instead of changing the scene file.
- Each revision file shows the original and revised passage side by side (a two-column table, or ORIGINAL and REVISED blocks), and gives a one-line reason for every change and every cut.
- Use the next color in the industry order: White, Blue, Pink, Yellow, Green, Goldenrod, Buff, Salmon, Cherry. Check `revisions/` to see which colors are already used.
- Apply a revision to the scene file only when the writer approves it, or when edit mode is `direct`.
