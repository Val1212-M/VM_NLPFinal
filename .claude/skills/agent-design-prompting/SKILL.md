---
name: agent-design-prompting
description: "Design Claude Code subagents and skills for this team: frontmatter, descriptions that trigger correctly, tool scoping, model choice, knowledge-first prompts. Use when creating or editing files in .claude/ or knowledge/."
---

# Agent design & prompting (S21)

Part of the Résumé ↔ Job Posting Matcher team. See [docs/expert-roster.md](../../../docs/expert-roster.md).

**Lead:** `meta-agent` · **Also used by:** `orchestrator`

## Project rules
- Agents in `.claude/agents/<name>.md` (`name`, `description` required); skills in `.claude/skills/<name>/SKILL.md`.
- Every agent body starts with: read `knowledge/<name>/README.md` first.
- Least-privilege tools: reviewers read-only; builders get Write/Edit/Bash.
- Model: opus for high-stakes reasoning, sonnet default, haiku for narrow config work.

## Checklist before you finish
- [ ] skills: entries resolve
- [ ] knowledge links resolve
- [ ] agent-brains.md updated

## Always true for this project
- Static Netlify site only: Python build step + Pyodide in the browser. No servers, functions or databases.
- The résumé is analysed in the browser and never leaves it.

## Read for details (with sources)
- [knowledge/meta-agent/README.md](../../../knowledge/meta-agent/README.md)
