# Working in this repo

- Agents live in `categories/<NN-department>/<name>.md`. That is the only place to edit them.
- Shared rules live in `shared/` and are inserted into agents between `<!-- SHARED:START -->` and `<!-- SHARED:END -->`. Never edit inside those markers.
- After any change to agents, `shared/`, or `tools/category-readmes.json`, run `python3 tools/build-catalog.py`. It regenerates department READMEs, every `plugin.json`, `.claude-plugin/marketplace.json`, the agent lists in `README.md`, `plugins/screenwriting/agents/`, the writing-guardrails skill, and `dist/iinkwell-screenwriting.plugin`.
- Commands and the other skills in `plugins/screenwriting/` are hand-written.
- Keep `script_translator.py` standard-library only, and round-trip `examples/sample.fountain` after changing it.
- Write for screenwriters: plain language, no developer jargon in anything a writer will see.
