---
description: Build a pitch kit for your script - logline options, comparable titles, one- and two-page synopses, and a query letter - ready to send to reps, producers, or contests.
argument-hint: "[who it's for, optional: e.g. 'managers', 'a contest', 'Netflix']"
---

Build a pitch kit for the current project. Audience: $ARGUMENTS (if empty, ask who it's going to: reps, producers, a network or streamer, a contest or fellowship).

1. Read `writers-room.md` and the script (ingest it with the script-translator skill first if it's only a .fdx or .pdf). Use the bible and any existing coverage in `notes/`.
2. Run **logline-crafter** and **comp-title-analyst** in parallel.
3. Show the writer the top three loglines and the top three "X meets Y" comp pairings, and ask them to pick (or accept your recommendation).
4. Run **query-and-synopsis-writer** with the chosen logline and comps, to write a one-page synopsis, a two-page synopsis, and a query letter tailored to the audience. For TV, add a short series overview.
5. Save everything to `pitch/`, and give the writer a short summary in chat with the chosen logline, the comps, and links to each document.
6. Offer to export any document as .docx or .pdf, and offer the next steps: a pitch deck (pitch-deck-writer) or taglines (trailer-copy-writer).

Never send anything to anyone. The writer reviews and sends.
