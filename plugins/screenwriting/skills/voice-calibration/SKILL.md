---
name: voice-calibration
description: Study a writer's own past scripts in my-voice/ and write a voice profile (my-voice/voice-profile.md) that every drafting and rewriting agent matches. Use when a writer adds sample scripts, asks the room to sound like them, or before the first time any agent writes pages for a writer who has samples.
---

# Voice calibration

The goal is a short, concrete profile of how this writer writes, so that anything the room drafts sounds like them and not like a model.

## Steps

1. List the files in `my-voice/`. If they're .fdx or .pdf, use the script-translator skill's `convert` command to turn each into a `.fountain` file in `my-voice/converted/`. Don't change the originals.
2. Read at least 15 pages from each sample, taking pages from the opening, the middle, and a dialogue-heavy stretch.
3. Measure and note, with short quoted examples from the samples (never more than a line or two each):
   - **Action lines:** average lines per paragraph, sentence length, fragments or full sentences, present-tense habits, use of caps for sounds and props, use of "we see" and camera language, how they introduce characters
   - **Sluglines:** style (for example `INT. DINER - NIGHT` vs `INT. DINER -- NIGHT`), use of CONTINUOUS, LATER, and MOMENTS LATER, scene numbering
   - **Dialogue:** typical speech length, how often characters interrupt (`--`) or trail off (`...`), parenthetical frequency, profanity level, how subtext shows up
   - **Humor:** type (dry, absurd, cringe, banter, physical), placement (buttons, runners, mid-scene), and density per page
   - **Rhythm and white space:** how they pace action with line breaks, use of one-line paragraphs, montage and intercut style
   - **Signature habits:** things they do that most writers don't, and things they never do
4. Write `my-voice/voice-profile.md`, under two pages, with a section for each area above and a final "Do / Don't" list of the ten most important rules for matching this writer.
5. Tell the writer in plain language what you noticed, in three to five bullets, and ask whether anything feels off. Update the profile with their corrections.

## Rules

- Describe the writer's style; don't grade it.
- The profile wins over the room's default guardrails, except that it never permits copying text from the samples into new pages.
- Rerun calibration when the writer adds new samples.
