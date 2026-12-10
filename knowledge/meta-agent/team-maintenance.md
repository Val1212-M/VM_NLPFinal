# Team maintenance

Sources: https://code.claude.com/docs/en/sub-agents · https://code.claude.com/docs/en/skills · [docs/expert-roster.md](../../docs/expert-roster.md)

## When adding or changing an agent
1. Update `docs/expert-roster.md` (role, skills) and `docs/agent-brains.md` (persona, model, rationale).
2. Create/edit `.claude/agents/<name>.md`: `name`, `description`, `tools`, `model`, `color`, `skills`.
3. Create `knowledge/<name>/README.md` (an index table) plus notes with **source links**.
4. The body must start with the knowledge-first rule: read `knowledge/<name>/README.md` before answering.
5. Update the routing cheatsheet in `knowledge/orchestrator/workflow.md` and the team table in `CLAUDE.md`.

## When adding a skill
1. `.claude/skills/<skill-name>/SKILL.md`, with a description under 1,536 chars and a body under 500 lines.
2. Add it to the `skills:` list of every agent that needs it (≤ 32 per agent), and to the matrix in
   `docs/expert-roster.md`.

## Checks
- Every `skills:` entry resolves to a folder in `.claude/skills/`.
- Every agent has a `knowledge/<name>/` folder whose README links resolve.
- Every knowledge note has at least one source link.
