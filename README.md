<p align="center">
  <img src="assets/iinkwell-avatar.png" alt="iinkwell" width="120" />
</p>

<h1 align="center">iinkwell Screenwriting Subagents</h1>

<p align="center">
  A writers' room for Claude: specialist agents for screenwriters, showrunners, and studios, from blank page to pitch.
</p>

<p align="center">
  <img src="https://img.shields.io/badge/subagents-31-e9a944" alt="31 subagents" />
  <img src="https://img.shields.io/badge/departments-7-e9a944" alt="7 departments" />
  <img src="https://img.shields.io/badge/license-Apache_2.0-f2ebe0" alt="Apache 2.0 license" />
</p>

---

Specialist agents that work like a real writers' room: development, structure, drafting, story editing, production prep, packaging, and a showrunner to run it all. Each agent is a plain Markdown file you can read, change, and share.

It's built for writers first:

- **Six slash commands instead of 31 agent names.** `/setup-script`, `/coverage`, `/punch-up`, `/table-read`, `/pitch-kit`, `/compile`.
- **Your files, your format.** Drop in a Final Draft `.fdx`, a `.fountain` file, or a PDF. Get pages back as `.fdx`, `.fountain`, `.pdf`, or `.docx`, formatted to industry standard.
- **Notes-only by default.** The room gives notes, options, and sample lines. It never changes your pages unless you say so, and even then it writes colored revision pages with a reason for every change.
- **It sounds like you.** Drop two or three of your own scripts in `my-voice/` and the room matches your rhythm, sluglines, and humor. Every writing agent also runs a guardrail that strips purple prose and machine-written tells.
- **Writer deliverables, not developer output.** Coverage memos with a grade grid, colored revision pages, and a room discussion that merges everyone's notes into one plan.

Built for Claude for now. The agents themselves are plain text, so packages for other AI tools can come later from the same files.

## Installation

### Claude desktop app (Cowork) - no terminal

1. Download `iinkwell-screenwriting.plugin` from the [latest release](https://github.com/iinkwell/screenwriting-subagents/releases/latest).
2. In the Claude desktop app, open **Customize → Plugins**, add the file, and turn it on.
3. Open a project folder and type `/setup-script`.

Or add this repository as a plugin marketplace from the same menu and install **iinkwell-screenwriting**.

### Claude Code

```bash
claude plugin marketplace add iinkwell/screenwriting-subagents
claude plugin install iinkwell-screenwriting@iinkwell
```

Want only one department? Install its plugin instead, for example `iinkwell-story-editing`. The department plugins hold agents only; the commands, file translation, and voice tools come with `iinkwell-screenwriting`.

### Manual

Copy any agent file into `~/.claude/agents/` (every project) or `.claude/agents/` (one project). Or run the interactive installer:

```bash
git clone https://github.com/iinkwell/screenwriting-subagents.git
cd screenwriting-subagents
./install-agents.sh
```

## Quick start

| Command | What it does | Changes your pages? |
|---|---|---|
| `/setup-script` | A few plain-English questions: format, page target, destination, how much the room may touch your pages, voice samples | No |
| `/coverage` | Studio coverage memo plus pacing and stakes reads, merged into one room discussion | No |
| `/punch-up` | Dialogue, comedy, and voice pass on a scene | Only in revision or direct mode |
| `/table-read` | How it plays aloud, and proposed trims against your page target | Only if you approve trims |
| `/pitch-kit` | Loglines, comps, synopses, and a query letter | No (writes to `pitch/`) |
| `/compile` | Your scenes back as `.fdx`, `.fountain`, `.pdf`, or `.docx` | No (writes to `exports/`) |

You can also call any agent directly by name, for example "have the continuity-checker look at act two".

## How a project is laid out

The room keeps everything in plain folders inside your project, so you can open any of it:

```
writers-room.md     your settings, written by /setup-script
scripts/            your original files, never modified
scenes/             the working script, one Fountain file per scene
revisions/blue/     proposed rewrites, side by side with reasons (then pink, yellow, ...)
notes/              coverage, punch lists, table-read reports
bible/  outlines/   world, characters, beat sheets, scene cards
pitch/  marketing/  synopses, queries, decks, taglines
exports/            compiled .fdx, .fountain, .pdf, .docx
my-voice/           your sample scripts and the voice profile
```

## Edit modes

| Mode | What the room does |
|---|---|
| **Notes only** (default) | Notes, options, and sample lines in chat. Never touches your script files. |
| **Revision pages** | Writes rewrites to `revisions/<color>/` next to the original, with a reason for every change, and waits for your OK. Colors follow the industry order: white, blue, pink, yellow, green, goldenrod, buff, salmon, cherry. |
| **Direct** | Edits scene files directly and lists what changed. |

Change modes any time with `/setup-script`.

## Categories

<!-- AGENTS:START -->
### [01. Development & Ideation](categories/01-development/)

**Plugin:** `iinkwell-development`

The blank-page phase: loglines, worlds, characters, research, and theme.

- [**character-architect**](categories/01-development/character-architect.md) - Characters feel thin, interchangeable, or passive and need deep psychological profiles: backstory, core wound, want versus need, contradictions, arc, and relationship webs
- [**logline-crafter**](categories/01-development/logline-crafter.md) - Premise is loose, long, or unfocused and needs to become a market-ready logline
- [**research-specialist**](categories/01-development/research-specialist.md) - Script needs factual grounding: historical periods, legal and medical procedure, police and military protocol, technical jargon, real places, or subcultures
- [**theme-weaver**](categories/01-development/theme-weaver.md) - Story's central argument is unclear, stated too directly, or explored from only one side
- [**world-builder**](categories/01-development/world-builder.md) - Story needs a consistent world: a series bible, magic or technology rules, historical or invented settings, geography, institutions, and social norms

### [02. Structuring & Outlining](categories/02-structure/)

**Plugin:** `iinkwell-structure`

The architecture phase: beat sheets, season arcs, scene cards, and pacing checks.

- [**beat-sheet-architect**](categories/02-structure/beat-sheet-architect.md) - Concept or logline needs a structural spine
- [**pacing-diagnoser**](categories/02-structure/pacing-diagnoser.md) - Audit an outline, beat sheet, or draft for pacing problems before they cost pages: late inciting incidents, sagging second acts, repetitive beats, stalled subplots, and rushed endings
- [**scene-card-outliner**](categories/02-structure/scene-card-outliner.md) - Beat sheet needs to become a scene-by-scene outline
- [**series-arc-planner**](categories/02-structure/series-arc-planner.md) - Planning multi-episode or multi-season television, limited series, podcasts, or serialized fiction

### [03. Drafting & Scene Execution](categories/03-drafting/)

**Plugin:** `iinkwell-drafting`

The writers' room: pages, dialogue, voice, comedy, action, and cold opens.

- [**action-choreographer**](categories/03-drafting/action-choreographer.md) - Write clear, visceral, readable action sequences: fights, chases, stunts, heists, disasters, and set pieces
- [**cold-open-specialist**](categories/03-drafting/cold-open-specialist.md) - Write or rework cold opens, teasers, prologues, and opening pages designed to hook a viewer or reader in the first three to five pages
- [**comedy-punch-up**](categories/03-drafting/comedy-punch-up.md) - Comedy pass on comedic scenes or scripts: new jokes, callbacks, escalation, runners, and sharper button lines
- [**dialogue-specialist**](categories/03-drafting/dialogue-specialist.md) - Focused dialogue pass: rhythm, subtext, interruption and overlap, and removing on-the-nose lines and exposition
- [**scene-drafter**](categories/03-drafting/scene-drafter.md) - Turn scene cards or an outline into raw screenplay pages in Fountain or standard screenplay format, with lean, kinetic action lines and visual storytelling
- [**voice-differentiator**](categories/03-drafting/voice-differentiator.md) - Audit dialogue across a script and confirm every character sounds distinct in vocabulary, cadence, and worldview

### [04. Story Editing & Script Doctoring](categories/04-story-editing/)

**Plugin:** `iinkwell-story-editing`

The critique phase: coverage, continuity, exposition, stakes, and sensitivity reads.

- [**continuity-checker**](categories/04-story-editing/continuity-checker.md) - Track continuity across drafts and episodes: props, injuries, wardrobe, timeline, character knowledge, spatial geography, names, and established canon
- [**exposition-auditor**](categories/04-story-editing/exposition-auditor.md) - Flag clumsy exposition: 'As you know, Bob' dialogue, info-dumps, backstory monologues, voiceover crutches, and unfilmable thoughts hidden in action lines
- [**sensitivity-consultant**](categories/04-story-editing/sensitivity-consultant.md) - Review how a script depicts cultures, ethnicities, religions, disabilities, medical and mental health conditions, gender and sexuality, trauma, and other marginalized experiences, flagging stereotypes, harmful tropes, and inaccuracies
- [**stakes-escalator**](categories/04-story-editing/stakes-escalator.md) - Find scenes where tension drops or consequences feel too low, and to propose ways to raise personal, external, and ticking-clock stakes
- [**story-analyst**](categories/04-story-editing/story-analyst.md) - Get studio-style script coverage: logline, synopsis, comments on story, character, structure, dialogue, and marketability, and a Pass / Consider / Recommend rating

### [05. Formatting, Polish & Production Prep](categories/05-production-prep/)

**Plugin:** `iinkwell-production-prep`

The greenlight phase: formatting, trims, table reads, breakdowns, and S&P.

- [**fountain-formatter**](categories/05-production-prep/fountain-formatter.md) - Enforce strict screenplay syntax in Fountain files: scene headings, character cues, parentheticals, dual dialogue, transitions, title pages, and page-break hygiene
- [**line-trimmer**](categories/05-production-prep/line-trimmer.md) - Cut a script down: bloated action paragraphs trimmed to three lines or fewer, redundant dialogue removed, and total length brought to a target page count (for example, 110 for a feature, 30 or 60 for TV)
- [**script-supervisor-prep**](categories/05-production-prep/script-supervisor-prep.md) - Generate production breakdowns from a locked script: character appearance matrix, location list, day and night splits, prop list, wardrobe changes, and special requirements such as stunts, vehicles, animals, minors, and visual effects
- [**standards-and-practices**](categories/05-production-prep/standards-and-practices.md) - Check broadcast, streaming, or network scripts for compliance risks: profanity, sexual content, violence, drug use, real people and brands, trademarks, copyrighted material, music, defamation, and product placement
- [**table-read-simulator**](categories/05-production-prep/table-read-simulator.md) - Evaluate how a script plays aloud: tongue-twisters, awkward rhythms, unclear speaker transitions, lines that are hard to act, and jokes that only work on the page

### [06. Pitching, Packaging & Marketing](categories/06-packaging/)

**Plugin:** `iinkwell-packaging`

The sell phase: decks, synopses, queries, comps, and trailer copy.

- [**comp-title-analyst**](categories/06-packaging/comp-title-analyst.md) - Identify commercially relevant comparable titles ('X meets Y'), research their performance and audience, and position a project in the current market
- [**pitch-deck-writer**](categories/06-packaging/pitch-deck-writer.md) - Turn a script and bible into punchy slide copy for pitch decks, lookbooks, and investor or network presentations
- [**query-and-synopsis-writer**](categories/06-packaging/query-and-synopsis-writer.md) - Write one-page, two-page, and five-page synopses, treatments, and tailored query letters for agents, managers, producers, fellowships, and contests
- [**trailer-copy-writer**](categories/06-packaging/trailer-copy-writer.md) - Pull the most dramatic lines and visual beats from a script and draft teaser and trailer scripts, poster taglines, loglines for listings, and social copy

### [07. Showrunner Layer](categories/07-showrunner/)

**Plugin:** `iinkwell-showrunner`

Meta agents that run the room and reconcile notes into one plan.

- [**notes-reconciler**](categories/07-showrunner/notes-reconciler.md) - Merge conflicting feedback, from agents, executives, producers, or a writers' group, into one prioritized, actionable punch list that won't break continuity
- [**showrunner-orchestrator**](categories/07-showrunner/showrunner-orchestrator.md) - Head writer: it reads a request, decides which specialist agents to dispatch in sequence or in parallel, and synthesizes their notes into a single revision plan
<!-- AGENTS:END -->

### Full bundle

**Plugin:** `iinkwell-screenwriting`

Every agent above, plus the six commands and four skills: [script-translator](plugins/screenwriting/skills/script-translator/SKILL.md), [writers-room-setup](plugins/screenwriting/skills/writers-room-setup/SKILL.md), [voice-calibration](plugins/screenwriting/skills/voice-calibration/SKILL.md), and [writing-guardrails](plugins/screenwriting/skills/writing-guardrails/SKILL.md).

## Understanding subagents

A subagent is a specialist Claude can hand work to. Each one has its own instructions, its own tool permissions, and its own context, so a long continuity check doesn't crowd out your conversation.

The room is set up so that:

- **Critics are read-only.** story-analyst, continuity-checker, voice-differentiator, exposition-auditor, stakes-escalator, sensitivity-consultant, pacing-diagnoser, table-read-simulator, and standards-and-practices can only read files. They report; they can't edit.
- **Heavy reasoning gets the strongest model.** showrunner-orchestrator, notes-reconciler, beat-sheet-architect, series-arc-planner, and story-analyst use `opus`.
- **Mechanical work gets the fastest model.** fountain-formatter and script-supervisor-prep use `haiku`.
- **Research agents can search the web.** research-specialist and comp-title-analyst cite their sources.

## Subagent structure

```markdown
---
name: continuity-checker
description: "When to use this agent, in one or two sentences."
tools: Read, Glob, Grep
model: sonnet
---

Role, then: When invoked, checklists, method, output format, and integration with other agents.
```

Shared rules (notes-only mode, revision pages, voice guardrails) live in `shared/` and are inserted into every agent by `tools/build-catalog.py`, so they stay identical everywhere.

## Contributing

New agents, better checklists, and fixes from working writers are welcome. See [CONTRIBUTING.md](CONTRIBUTING.md).

## License

Apache License 2.0. See [LICENSE](LICENSE) and [NOTICE](NOTICE).

"iinkwell" and the iinkwell logo are trademarks of iinkwell and aren't covered by the license. You're welcome to share and adapt these agents. If you share a changed version, give it its own name and logo.

These agents are writing tools. They don't replace professional script consultants, sensitivity readers with lived experience, clearance attorneys, or legal advice.
