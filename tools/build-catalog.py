#!/usr/bin/env python3
"""Regenerate plugin.json, marketplace.json and the agent lists in README files
from the agent frontmatter. Run from the repo root: python3 tools/build-catalog.py"""
import json, re, pathlib, shutil

ROOT = pathlib.Path(__file__).resolve().parent.parent
VERSION = "0.1.0"
OWNER = {"name": "iinkwell", "url": "https://github.com/iinkwell"}
REPO = "https://github.com/iinkwell/screenwriting-subagents"

CATS = [
  ("01-development", "Development & Ideation", "iinkwell-development", "development",
   "The blank-page phase: loglines, worlds, characters, research, and theme.",
   ["logline", "worldbuilding", "series-bible", "character", "research", "theme"]),
  ("02-structure", "Structuring & Outlining", "iinkwell-structure", "structure",
   "The architecture phase: beat sheets, season arcs, scene cards, and pacing checks.",
   ["beat-sheet", "save-the-cat", "story-circle", "outline", "season-arc", "pacing"]),
  ("03-drafting", "Drafting & Scene Execution", "iinkwell-drafting", "drafting",
   "The writers' room: pages, dialogue, voice, comedy, action, and cold opens.",
   ["screenplay", "fountain", "dialogue", "comedy", "action", "teaser"]),
  ("04-story-editing", "Story Editing & Script Doctoring", "iinkwell-story-editing", "editing",
   "The critique phase: coverage, continuity, exposition, stakes, and sensitivity reads.",
   ["coverage", "continuity", "exposition", "stakes", "sensitivity", "script-doctor"]),
  ("05-production-prep", "Formatting, Polish & Production Prep", "iinkwell-production-prep", "production",
   "The greenlight phase: formatting, trims, table reads, breakdowns, and S&P.",
   ["formatting", "page-count", "table-read", "breakdown", "standards-and-practices"]),
  ("06-packaging", "Pitching, Packaging & Marketing", "iinkwell-packaging", "marketing",
   "The sell phase: decks, synopses, queries, comps, and trailer copy.",
   ["pitch-deck", "synopsis", "query-letter", "comps", "trailer", "tagline"]),
  ("07-showrunner", "Showrunner Layer", "iinkwell-showrunner", "orchestration",
   "Meta agents that run the room and reconcile notes into one plan.",
   ["orchestration", "showrunner", "notes", "revision-plan"]),
]

CAT_INFO = json.loads((ROOT / "tools" / "category-readmes.json").read_text())
SHARED = {n: (ROOT / "shared" / f"{n}.md").read_text().strip()
          for n in ("room-rules", "voice-guardrails", "critic-rules")}
# Agents that write pages or copy get the voice guardrails on top of the room rules.
VOICE_AGENTS = {"logline-crafter", "character-architect", "world-builder", "theme-weaver",
                "beat-sheet-architect", "series-arc-planner", "scene-card-outliner",
                "scene-drafter", "dialogue-specialist", "comedy-punch-up", "action-choreographer",
                "cold-open-specialist", "line-trimmer", "pitch-deck-writer",
                "query-and-synopsis-writer", "trailer-copy-writer", "notes-reconciler",
                "showrunner-orchestrator"}

def inject_shared(path, meta):
    """Insert the shared rule blocks just before the agent's closing line."""
    blocks = []
    if "Write" in meta["tools"]:
        blocks.append(SHARED["room-rules"])
        if meta["name"] in VOICE_AGENTS:
            blocks.append(SHARED["voice-guardrails"])
    else:
        blocks.append(SHARED["critic-rules"])
    region = ("<!-- SHARED:START (generated from shared/, do not edit here) -->\n"
              + "\n\n".join(blocks) + "\n<!-- SHARED:END -->")
    text = path.read_text()
    if "<!-- SHARED:START" in text:
        text = re.sub(r"<!-- SHARED:START.*?<!-- SHARED:END -->", region, text, flags=re.S)
    else:
        body = text.rstrip("\n")
        head, last = body.rsplit("\n\n", 1)
        text = f"{head}\n\n{region}\n\n{last}\n"
    path.write_text(text)

def front(p):
    t = p.read_text()
    m = re.match(r"---\n(.*?)\n---\n", t, re.S)
    d = {}
    for line in m.group(1).splitlines():
        k, v = line.split(":", 1)
        d[k.strip()] = v.strip().strip('"')
    return d

def short(desc):
    s = re.sub(r"^Use this agent (when|to|for|as) ", "", desc)
    s = s.split(". ")[0].rstrip(".")
    s = re.sub(r"^an? |^the ", "", s)
    return s[0].upper() + s[1:]

def replace_block(text, body):
    return re.sub(r"<!-- AGENTS:START -->.*<!-- AGENTS:END -->",
                  "<!-- AGENTS:START -->\n" + body.rstrip() + "\n<!-- AGENTS:END -->", text, flags=re.S)

plugins, readme_sections, total = [], [], 0
for folder, title, plugin, category, blurb, keywords in CATS:
    d = ROOT / "categories" / folder
    agents = sorted(d.glob("*.md"))
    agents = [a for a in agents if a.name != "README.md"]
    total += len(agents)
    metas = [(a, front(a)) for a in agents]
    for a, m in metas:
        inject_shared(a, m)
    (d / ".claude-plugin").mkdir(exist_ok=True)
    shutil.copy(ROOT / "assets" / "iinkwell-avatar.png", d / ".claude-plugin" / "icon.png")
    (d / ".claude-plugin" / "plugin.json").write_text(json.dumps({
        "name": plugin, "version": VERSION, "description": blurb,
        "author": OWNER, "repository": REPO, "license": "Apache-2.0",
        "keywords": keywords,
        "agents": [f"./{a.name}" for a, _ in metas]}, indent=2) + "\n")
    plugins.append({"name": plugin, "source": f"./categories/{folder}", "description": blurb,
                    "version": VERSION, "category": category, "keywords": keywords})
    # category README agent list + quick table
    lines = []
    for a, m in metas:
        ro = " (read-only)" if "Write" not in m["tools"] else ""
        lines.append(f"### [{m['name']}]({a.name})\n\n{m['description']}\n\n"
                     f"- Model: `{m['model']}`\n- Tools: `{m['tools']}`{ro}\n")
    lines.append("## Quick Selection Guide\n\n| If you need to... | Use |\n|---|---|")
    for a, m in metas:
        lines.append(f"| {short(m['description'])} | **{m['name']}** |")
    info = CAT_INFO[folder]
    combos = "\n".join(f"- {c}" for c in info["combos"])
    (d / "README.md").write_text(
        f"# {title}\n\n**Plugin:** `{plugin}`\n\n{info['intro']}\n\n"
        f"```bash\nclaude plugin install {plugin}@iinkwell\n```\n\n"
        f"## Available Subagents\n\n" + "\n".join(lines) + "\n\n"
        f"## Common Combinations\n\n{combos}\n\n"
        "## Best Practices\n\n"
        "- Keep project canon in files (`bible/`, `outlines/`, `scripts/`, `notes/`) so every agent reads the same source of truth.\n"
        "- Run read-only critics in parallel; run agents that edit the same file one at a time.\n"
        "- Review every change before you accept it. These agents draft and advise; the writer decides.\n"
        "\n<!-- Generated by tools/build-catalog.py. Edit tools/category-readmes.json or the agent files, then rerun. -->\n")
    sec = [f"### [{folder[:2]}. {title}](categories/{folder}/)\n\n**Plugin:** `{plugin}`\n\n{blurb}\n"]
    for a, m in metas:
        sec.append(f"- [**{m['name']}**](categories/{folder}/{a.name}) - {short(m['description'])}")
    readme_sections.append("\n".join(sec) + "\n")

# ---- the all-in-one writers' room bundle (commands + skills + every agent)
import shutil, zipfile
bundle = ROOT / "plugins" / "screenwriting"
agents_dir = bundle / "agents"
if agents_dir.exists():
    shutil.rmtree(agents_dir)
agents_dir.mkdir(parents=True)
for f in sorted((ROOT / "categories").glob("*/*.md")):
    if f.name != "README.md":
        shutil.copy(f, agents_dir / f.name)
# agents/ holds only agent files: a README here would be loaded as an agent.
g = bundle / "skills" / "writing-guardrails"
g.mkdir(parents=True, exist_ok=True)
(g / "SKILL.md").write_text(
    "---\nname: writing-guardrails\ndescription: The room's voice and anti-AI-tell checklist for screenplay pages and pitch copy. "
    "Use before handing back any drafted or rewritten pages, loglines, synopses, or deck copy, and when a writer asks "
    "whether pages sound machine-written.\n---\n\n# Writing guardrails\n\n"
    "Run this checklist over anything the room wrote before the writer sees it. Fix what you find; don't just list it.\n\n"
    + SHARED["voice-guardrails"].split("\n", 1)[1].strip() + "\n\n"
    + SHARED["room-rules"].split("\n", 1)[1].strip() + "\n\n"
    "<!-- Generated by tools/build-catalog.py from shared/. -->\n")
BUNDLE = {"name": "iinkwell-screenwriting", "version": VERSION,
          "description": f"The whole iinkwell writers' room in one install: {total} specialist agents, six slash commands "
                         "(/setup-script, /coverage, /punch-up, /table-read, /pitch-kit, /compile), Final Draft, Fountain and PDF "
                         "translation, voice calibration, and notes-only mode by default.",
          "author": OWNER, "repository": REPO, "license": "Apache-2.0",
          "keywords": ["screenwriting", "writers-room", "final-draft", "fountain", "coverage", "pitch", "tv", "film"]}
(bundle / ".claude-plugin").mkdir(exist_ok=True)
shutil.copy(ROOT / "assets" / "iinkwell-avatar.png", bundle / ".claude-plugin" / "icon.png")
(bundle / ".claude-plugin" / "plugin.json").write_text(json.dumps(BUNDLE, indent=2) + "\n")
plugins.insert(0, {"name": BUNDLE["name"], "source": "./plugins/screenwriting", "description": BUNDLE["description"],
                   "version": VERSION, "category": "screenwriting", "keywords": BUNDLE["keywords"]})
dist = ROOT / "dist"; dist.mkdir(exist_ok=True)
with zipfile.ZipFile(dist / "iinkwell-screenwriting.plugin", "w", zipfile.ZIP_DEFLATED) as z:
    for f in sorted(bundle.rglob("*")):
        if f.is_file() and "__pycache__" not in f.parts:
            z.write(f, f.relative_to(bundle))

(ROOT / ".claude-plugin" / "marketplace.json").write_text(json.dumps({
    "name": "iinkwell", "owner": OWNER,
    "metadata": {"version": VERSION,
                 "description": f"{total} Claude Code subagents for screenwriters, writers' rooms, and studios, organized in {len(CATS)} departments from blank page to pitch."},
    "plugins": plugins}, indent=2) + "\n")
rm = ROOT / "README.md"
t = replace_block(rm.read_text(), "\n".join(readme_sections))
t = re.sub(r"subagents-\d+-", f"subagents-{total}-", t)
rm.write_text(t)
print(f"{total} agents in {len(CATS)} department plugins + the screenwriting bundle")
