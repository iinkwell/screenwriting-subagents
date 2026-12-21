# Contributing

Thanks for helping build the room. Contributions from working writers, script coordinators, development executives, and anyone who has sat in a room are especially welcome.

## Adding an agent

1. Pick the department folder in `categories/` that fits. If none does, open an issue first.
2. Create `categories/<department>/<agent-name>.md`, using kebab-case for the name.
3. Use this frontmatter:
   ```markdown
   ---
   name: agent-name
   description: "Use this agent when ... Invoke it ... (two or three sentences: when to use it, and whether it only reports)."
   tools: Read, Glob, Grep
   model: sonnet
   ---
   ```
   - Critics that only report get `tools: Read, Glob, Grep`.
   - Agents that write files add `Write, Edit`. Agents that research add `WebSearch, WebFetch`.
   - `model` is `opus` for heavy story reasoning, `sonnet` for most work, and `haiku` for mechanical formatting.
4. Write the body in the house shape: a role paragraph, "When invoked:", one or more checklists, method sections, "Output format:", "Integration with other agents:", and a one-line closing principle.
5. Don't write notes-only, revision-page, or voice rules into the agent. Those live in `shared/` and are inserted for you.
6. Run `python3 tools/build-catalog.py`. It updates the department README, `plugin.json`, the root `marketplace.json`, the README lists, and the bundle in `plugins/screenwriting/`.

## Changing an existing agent

Edit the file in `categories/`, never the copy in `plugins/screenwriting/agents/`, then run the build script.

## Versions

The build script sets every plugin to the version in `tools/build-catalog.py` (`VERSION`). Bump it in a release PR whenever any agent, command, or skill changes, so installed plugins pick up the update.

## The script translator

`plugins/screenwriting/skills/script-translator/scripts/script_translator.py` must stay standard-library only, so it runs in any sandbox. Before a PR that touches it, round-trip `examples/sample.fountain` through `.fdx`, `.pdf`, and back, and confirm nothing is lost.

## What we don't accept

- Agents whose main purpose is promoting a product or service
- Agents that reproduce copyrighted scripts, or that are built to imitate a specific living writer's work
- Changes that make agents edit a writer's pages without permission

By contributing, you agree your contribution is licensed under the Apache License 2.0.
